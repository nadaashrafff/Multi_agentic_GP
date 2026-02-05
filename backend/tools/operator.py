"""
Operator: System operations for A/B Street headless server.
NO LLM CALLS - Pure logic only.
Manages server lifecycle and simulation execution.
"""

import subprocess
import requests
import time
import logging
import os
import signal
import json
from typing import Dict, Any, Optional, List
from pathlib import Path
from backend.utils.config import MAP_PROFILES, DEFAULT_MAP_PROFILE

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Operator:
    """
    Controls the A/B Street headless server and runs simulations.
    Manages subprocess lifecycle and HTTP API communication.
    """
    
    def __init__(
        self,
        headless_binary_path: Optional[str] = None,
        host: str = "127.0.0.1",
        port: int = 5000,
        map_profile: str = DEFAULT_MAP_PROFILE
    ):
        """
        Initialize the Operator.
        
        Args:
            headless_binary_path: Path to the headless binary. If None, auto-detect.
            host: Server host (default: 127.0.0.1)
            port: Server port (default: 5000)
            map_profile: Map profile to use (default: from config)
        """
        self.host = host
        self.port = port
        self.base_url = f"http://{host}:{port}"
        self.process: Optional[subprocess.Popen] = None
        self.map_profile = map_profile
        
        # Get map configuration
        self.map_config = MAP_PROFILES.get(map_profile, {})
        
        # Auto-detect binary path if not provided
        if headless_binary_path is None:
            # abstreet_ahmed is now inside cairo_sim_workspace
            workspace = Path(__file__).parent.parent.parent  # cairo_sim_workspace root
            headless_binary_path = str(workspace / "abstreet_ahmed" / "target" / "release" / "headless")
        
        self.binary_path = headless_binary_path
        logger.info(f"Operator initialized for {self.base_url}")
        logger.info(f"Map profile: {map_profile} ({self.map_config.get('display_name', 'Unknown')})")
        logger.info(f"Binary path: {self.binary_path}")
    
    def start_server(
        self,
        map_path: Optional[str] = None,
        scenario_path: Optional[str] = None,
        rng_seed: int = 42,
        wait_seconds: int = 30
    ) -> bool:
        """
        Start the headless server as a subprocess.
        
        Args:
            map_path: Optional path to map .bin file
            scenario_path: Optional path to scenario .bin file
            rng_seed: Random seed for simulation
            wait_seconds: Seconds to wait for server startup
        
        Returns:
            True if server started successfully
        
        Raises:
            FileNotFoundError: If binary doesn't exist
            RuntimeError: If server fails to start
        """
        if not os.path.exists(self.binary_path):
            raise FileNotFoundError(f"Headless binary not found: {self.binary_path}")
        
        if self.process is not None:
            logger.warning("Server already running (internal process exists)")
            return True
        
        # PROACTIVE: Kill any orphaned headless processes on the target port
        # This ensures we don't connect to a server running the wrong map
        try:
            import subprocess
            logger.info(f"🧹 Cleaning up any legacy processes on port {self.port}...")
            # Use pkill to clear any orphaned headless processes
            subprocess.run(["pkill", "-f", "headless"], capture_output=True)
            time.sleep(1) # Give it a moment to clear
        except Exception as e:
            logger.debug(f"Process cleanup warning: {e}")
        
        # Use scenario path from map profile if available
        if scenario_path is None:
            scenario_path = self.map_config.get(
                "scenario_path",
                "data/system/zz/oneshot/scenarios/map (2)/blank_scenario.bin"
            )
        
        logger.info(f"Using scenario path: {scenario_path}")
        logger.info(f"Map profile config: {self.map_config}")
        
        # Build command
        cmd = [
            self.binary_path,
            f"--ip={self.host}",
            f"--port={self.port}",
            f"--rng-seed={rng_seed}",
            f"--scenario={scenario_path}"
        ]
        
        logger.info(f"Starting server: {' '.join(cmd)}")
        
        # The headless binary needs to be run from the abstreet_ahmed directory
        # The binary is at: parent/abstreet_ahmed/target/release/headless
        # So we need to use abstreet_ahmed as working directory
        binary_dir = Path(self.binary_path).parent  # target/release/
        target_dir = binary_dir.parent  # target/
        abstreet_ahmed_dir = target_dir.parent  # abstreet_ahmed/
        working_dir = str(abstreet_ahmed_dir)
        
        # Start process
        self.process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=working_dir
        )
        
        # Wait for server to be ready
        logger.info(f"Waiting {wait_seconds}s for server to start...")
        time.sleep(wait_seconds)
        
        # Check if server is responsive
        try:
            response = self.get_time()
            logger.info(f"✓ Server started successfully. Current time: {response}")
            return True
        except Exception as e:
            logger.error(f"Server failed to start or is unresponsive: {e}")
            return False
            
            # Check if process crashed
            if self.process.poll() is not None:
                # Process terminated
                _, stderr = self.process.communicate(timeout=1)
                logger.error(f"Server stderr: {stderr}")
            
            self.stop_server()
            raise RuntimeError(f"Server startup failed: {e}")
    
    def stop_server(self) -> bool:
        """
        Stop the headless server.
        
        Returns:
            True if server was stopped
        """
        if self.process is None:
            logger.warning("No server process to stop")
            return False
        
        logger.info("Stopping server...")
        self.process.terminate()
        
        try:
            self.process.wait(timeout=5)
            logger.info("✓ Server stopped")
        except subprocess.TimeoutExpired:
            logger.warning("Server didn't stop gracefully, killing...")
            self.process.kill()
            self.process.wait()
        
        self.process = None
        return True
    
    def is_running(self) -> bool:
        """
        Check if the server is running and responsive.
        
        Returns:
            True if server is running and responsive
        """
        try:
            response = requests.get(f"{self.base_url}/sim/get-time", timeout=2)
            return response.status_code == 200
        except:
            return False
    
    def ensure_server_running(self, max_retries: int = 3, force_restart: bool = False) -> None:
        """
        Ensure the headless server is running, starting it if necessary.
        
        Args:
            max_retries: Maximum number of startup attempts
            force_restart: If True, kill any existing process and start fresh
        """
        if not force_restart and self.is_running():
            logger.debug("✓ Headless server already running and responsive")
            return
        
        if force_restart:
            logger.info("🔄 Force restart requested, stopping current server...")
            self.stop_server()
        else:
            logger.info("📡 Headless server not running or unresponsive, starting automatically...")
        
        for attempt in range(1, max_retries + 1):
            try:
                logger.info(f"Attempt {attempt}/{max_retries} to start server")
                if self.start_server():
                    logger.info("✅ Server started successfully")
                    return
            except Exception as e:
                logger.warning(f"Startup attempt {attempt} failed: {e}")
                if attempt < max_retries:
                    wait_time = 3 * attempt
                    logger.info(f"Retrying in {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    raise RuntimeError(f"Failed to start headless server: {e}")
    
    # ===== API Methods =====
    
    def _get(self, endpoint: str, params: Optional[Dict[str, str]] = None) -> str:
        """
        Make a GET request to the headless server.
        Auto-starts server if not running (production-ready!).
        
        Args:
            endpoint: API endpoint (e.g., "/sim/get-time")
            params: Optional query parameters
        
        Returns:
            Response text
        
        Raises:
            requests.HTTPError: If request fails
        """
        # Auto-start server if needed
        self.ensure_server_running()
        
        url = f"{self.base_url}{endpoint}"
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        return response.text
    
    def _post(self, endpoint: str, data: Dict[str, Any]) -> str:
        """
        Make a POST request to the headless server.
        Auto-starts server if not running (production-ready!).
        
        Args:
            endpoint: API endpoint
            data: Data to send (will be JSON-encoded)
        
        Returns:
            Response text
        
        Raises:
            requests.HTTPError: If request fails
        """
        # Auto-start server if needed
        self.ensure_server_running()
        
        url = f"{self.base_url}{endpoint}"
        response = requests.post(url, json=data, timeout=30)
        response.raise_for_status()
        return response.text
    
    # Simulation Control
    
    def get_time(self) -> str:
        """
        Get current simulation time.
        
        Returns:
            Time string (e.g., "00:00:00.0")
        """
        return self._get("/sim/get-time")
    
    def goto_time(self, target_time: str) -> str:
        """
        Advance simulation to a specific time.
        
        Args:
            target_time: Target time in "HH:MM:SS" format
        
        Returns:
            Response message
        """
        return self._get("/sim/goto-time", params={"t": target_time})
    
    def reset_simulation(self) -> str:
        """
        Reset the simulation to initial state.
        
        Returns:
            Response message
        """
        return self._get("/sim/reset")
    
    def load_blank_map(self, map_path: str) -> str:
        """
        Load a new map with blank simulation.
        
        Args:
            map_path: Path to .bin map file
        
        Returns:
            Response message
        """
        return self._get("/sim/load-blank", params={"map": map_path})
    
    def add_person(self, person_scenario: Dict[str, Any]) -> str:
        """
        Add a new person to the running simulation.
        
        Args:
            person_scenario: Either ExternalPerson JSON {"trips": [...]}
                           OR full scenario {"scenario_name": "...", "people": [{...}]}
        
        Returns:
            Response message (e.g., "PersonID(123) created")
        
        Raises:
            requests.HTTPError: If the API returns an error
        """
        # Extract person object if we got full scenario structure
        if "people" in person_scenario and "scenario_name" in person_scenario:
            # Full scenario - extract first person
            person_data = person_scenario["people"][0]
            logger.info(f"Extracted person from scenario '{person_scenario['scenario_name']}'")
        else:
            # Already a person object
            person_data = person_scenario
        
        logger.info("Submitting new person to simulation...")
        logger.info(f"Person JSON: {person_data}")
        try:
            response = self._post("/sim/new-person", data=person_data)
            logger.info(f"✓ Person added: {response}")
            return response
        except requests.HTTPError as e:
            logger.error(f"Failed to add person: {e.response.text}")
            raise
    
    def get_trip_estimate(self, origin_street: str, destination_street: str, mode: str = "drive") -> Dict[str, Any]:
        """
        Use the CUSTOM /map/get-trip-estimate endpoint (abstreet_ahmed feature!).
        
        This endpoint:
        - Takes street NAMES directly (Arabic or English)
        - Does pathfinding internally
        - Runs simulation automatically
        - Returns distance and time
        
        Args:
            origin_street: Origin street name (e.g., "شارع الامل")
            destination_street: Destination street name (e.g., "شارع الكوثر")
            mode: "drive" or "walk"
        
        Returns:
            {"distance": "656.5829m", "time": "1min 5.7s"}
        
        Raises:
            ValueError: If streets not found in map
            RuntimeError: If server error occurs
            ConnectionError: If server is unreachable
        """
        try:
            # First attempt
            try:
                self.ensure_server_running()
                response = self._get("/map/get-trip-estimate", params={
                    "x": origin_street,
                    "y": destination_street,
                    "mode": mode.lower()
                })
            except (ConnectionError, requests.ConnectionError) as conn_err:
                # If connection fails, try ONE force restart
                logger.warning(f"Connection failed, attempting force restart: {conn_err}")
                self.ensure_server_running(force_restart=True)
                # Retry once
                response = self._get("/map/get-trip-estimate", params={
                    "x": origin_street,
                    "y": destination_street,
                    "mode": mode.lower()
                })
            
            # Response is JSON: {"distance": "...", "time": "..."}
            result = json.loads(response)
            logger.info(f"✅ Trip estimate: {result['distance']}, {result['time']}")
            return result
            
        except requests.ConnectionError as e:
            logger.error(f"Server connection failed: {e}")
            raise ConnectionError(
                "Cannot connect to the headless server. "
                "Please check if the server is running."
            )
        except requests.Timeout as e:
            logger.error(f"Trip estimate request timed out: {e}")
            raise RuntimeError(
                "The trip estimate request timed out. "
                "The map might be too complex or the server is overloaded."
            )
        except requests.HTTPError as e:
            logger.error(f"HTTP error from server: {e}")
            error_msg = e.response.text if hasattr(e, 'response') else str(e)
            
            # Check for specific error types
            if 'not found' in error_msg.lower() or 'no path' in error_msg.lower():
                raise ValueError(
                    f"Could not find a route between '{origin_street}' and '{destination_street}'. "
                    f"Please verify the street names are correct and exist in the map."
                )
            else:
                raise RuntimeError(f"Server error: {error_msg}")
        
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON response: {e}")
            raise RuntimeError(
                "Received invalid response from server. "
                "The server might be experiencing issues."
            )
        
        except Exception as e:
            logger.error(f"Unexpected error in get_trip_estimate: {e}", exc_info=True)
            raise RuntimeError(f"An unexpected error occurred: {str(e)}")
    
    # Data Querying
    
    def get_finished_trips(self) -> List[Dict[str, Any]]:
        """
        Get all finished trips.
        
        Returns:
            List of finished trip data
        """
        response = self._get("/data/get-finished-trips")
        import json
        return json.loads(response)
    
    def get_agent_positions(self) -> Dict[str, Any]:
        """
        Get current positions of all agents.
        
        Returns:
            Agent position data
        """
        response = self._get("/data/get-agent-positions")
        import json
        return json.loads(response)
    
    def get_road_throughput(self) -> Dict[str, Any]:
        """
        Get road throughput data.
        
        Returns:
            Road throughput data
        """
        response = self._get("/data/get-road-thruput")
        import json
        return json.loads(response)
    
    
    # High-level operation
    
    def run_simulation(
        self,
        person_scenario: Dict[str, Any],
        duration_hours: int = 1,
        check_interval_minutes: int = 15
    ) -> Dict[str, Any]:
        """
        Run a complete simulation workflow:
        1. Add person to simulation
        2. Advance time
        3. Collect results
        
        Args:
            person_scenario: ExternalPerson JSON
            duration_hours: How long to run simulation (in sim hours)
            check_interval_minutes: How often to check progress (in sim minutes)
        
        Returns:
            Dict with simulation results
        """
        if not self.is_running():
            raise RuntimeError("Server is not running. Call start_server() first.")
        
        # Reset simulation to ensure we start from 00:00:00
        logger.info("Resetting simulation to initial state...")
        self.reset_simulation()
        
        # Get current time
        current_time = self.get_time()
        logger.info(f"Starting simulation at: {current_time}")
        
        # Add person
        add_response = self.add_person(person_scenario)
        
        # Parse current time to find start minute
        # Assuming format HH:MM:SS.s or HH:MM:SS
        time_parts = current_time.split(":")
        current_h = int(time_parts[0])
        current_m = int(time_parts[1])
        start_minute = current_h * 60 + current_m
        
        # Ensure we run long enough to cover typical 8 AM departures
        # If duration_hours is too short, extend it
        min_duration_hours = 1  # Just run for 1 hour minimum for now
        actual_duration = max(duration_hours, min_duration_hours)
        end_minute = start_minute + (actual_duration * 60)
        
        # Initialize results
        results = {
            "person_created": add_response,
            "checkpoints": [],
            "start_time": current_time,
            "duration_hours": actual_duration
        }
        
        # Advance time in intervals, starting from NEXT interval
        for i in range(start_minute + check_interval_minutes, end_minute + 1, check_interval_minutes):
            hour = (i // 60) % 24
            minute = i % 60
            target = f"{hour:02d}:{minute:02d}:00"
            
            logger.info(f"Advancing to {target}...")
            try:
                self.goto_time(target)
                
                # Collect data at checkpoint
                checkpoint = {
                    "time": target,
                    "agent_positions": self.get_agent_positions(),
                    "finished_trips": self.get_finished_trips()
                }
                results["checkpoints"].append(checkpoint)
                
            except requests.HTTPError as e:
                # If we try to go to a time in the past or same time, log and skip
                logger.warning(f"Could not advance to {target}: {e}")
                continue
        
        logger.info("✓ Simulation complete")
        return results
    
    def simulate_trip(
        self,
        scenario_json: Dict[str, Any],
        origin_street: str,
        destination_street: str,
        mode: str = "drive"
    ) -> Dict[str, Any]:
        """
        High-level method to simulate a trip using scenario JSON from Architect.
        
        This is the PRIMARY method for the multi-agent workflow.
        Takes the scenario generated by Architect and returns trip estimates.
        
        Args:
            scenario_json: Complete scenario JSON from Architect (with _metadata)
            origin_street: Origin street name (Arabic or English)
            destination_street: Destination street name (Arabic or English)
            mode: Trip mode ("drive", "walk", "bike", "transit")
        
        Returns:
            Complete result dict:
            {
                "success": True,
                "distance": "656.5829m",
                "time": "1min 5.7s",
                "origin": "شارع أم كلثوم",
                "destination": "طريق السادات",
                "mode": "drive",
                "scenario": {...},
                "scenario_filename": "ar_xxx_to_ar_yyy_timestamp.json"
            }
        """
        logger.info(f"🚀 Simulating trip: {origin_street} → {destination_street}")
        
        try:
            # Get trip estimate using the street names
            estimate = self.get_trip_estimate(
                origin_street=origin_street,
                destination_street=destination_street,
                mode=mode
            )
            
            # Extract metadata from scenario if available
            metadata = scenario_json.get("_metadata", {})
            
            result = {
                "success": True,
                "distance": estimate.get("distance", "N/A"),
                "time": estimate.get("time", "N/A"),
                "origin": origin_street,
                "destination": destination_street,
                "mode": mode,
                "scenario": scenario_json,
                "scenario_filename": metadata.get("filename", "scenario.json")
            }
            
            logger.info(f"✅ Trip simulation complete: {result['distance']}, {result['time']}")
            return result
            
        except ValueError as e:
            # Street not found or no route
            logger.error(f"Trip simulation failed (street/route error): {e}")
            return {
                "success": False,
                "error": str(e),
                "error_type": "route_error",
                "origin": origin_street,
                "destination": destination_street,
                "mode": mode,
                "scenario": scenario_json
            }
            
        except ConnectionError as e:
            # Server connection issue
            logger.error(f"Trip simulation failed (connection): {e}")
            return {
                "success": False,
                "error": str(e),
                "error_type": "connection_error",
                "origin": origin_street,
                "destination": destination_street,
                "mode": mode,
                "scenario": scenario_json
            }
            
        except Exception as e:
            # Unknown error
            logger.error(f"Trip simulation failed (unexpected): {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "error_type": "unknown_error",
                "origin": origin_street,
                "destination": destination_street,
                "mode": mode,
                "scenario": scenario_json
            }


# Example usage (commented out for production)
if __name__ == "__main__":
    op = Operator()
    
    # Start server
    # op.start_server()
    
    # Check status
    # print(f"Server running: {op.is_running()}")
    # print(f"Current time: {op.get_time()}")
    
    # Stop server
    # op.stop_server()

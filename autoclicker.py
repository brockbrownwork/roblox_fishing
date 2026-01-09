import time
import threading
import keyboard
import pydirectinput

# --- Configuration ---
TOGGLE_KEY = 'F7'
EXIT_KEY = 'esc'
CLICK_INTERVAL = 0.01  # Time in seconds between clicks (0.1 = 10 clicks/sec)

# --- State ---
clicking = False
program_running = True

def clicker_task():
    """Background thread that performs the clicking when enabled."""
    global clicking, program_running
    
    while program_running:
        if clicking:
            pydirectinput.click()
            time.sleep(CLICK_INTERVAL)
        else:
            # Sleep briefly to reduce CPU usage when not clicking
            time.sleep(0.1)

def toggle_clicking():
    """Toggles the clicking state on/off."""
    global clicking
    clicking = not clicking
    status = "ON" if clicking else "OFF"
    print(f"Autoclicker: {status}")

# --- Main Execution ---
if __name__ == "__main__":
    print(f"--- Python Autoclicker ---")
    print(f"Press [{TOGGLE_KEY}] to toggle clicking.")
    print(f"Press [{EXIT_KEY}] to stop the script.")

    # Start the clicker thread
    click_thread = threading.Thread(target=clicker_task)
    click_thread.start()

    # Set up the hotkey
    keyboard.add_hotkey(TOGGLE_KEY, toggle_clicking)

    # Keep the main thread alive until exit key is pressed
    keyboard.wait(EXIT_KEY)
    
    # Cleanup
    program_running = False
    click_thread.join()
    print("\nExiting...")

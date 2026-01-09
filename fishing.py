import time
import numpy as np
import keyboard
import pydirectinput
import mss
import math

# --- CONFIGURATION ---
COORDS_FISHING_CLICK = (968, 837)
COORDS_CATCH_BUTTON = (1257, 843)
REGION_FLAT_BIT = (946, 826, 28, 8)        
REGION_SPLASH_ZONE = (781, 478, 391, 438) 

SPLASH_THRESHOLD = 15
COLOR_CHANGE_THRESHOLD = 30

# --- SETUP ---
pydirectinput.FAILSAFE = False
pydirectinput.PAUSE = 0  # CRITICAL: Removes library delays for smooth movement
bot_running = False

sct = mss.mss()

def toggle_bot():
    global bot_running
    bot_running = not bot_running
    if bot_running:
        print("\n[ON] Resuming fishing...")
    else:
        pydirectinput.mouseUp()
        print("\n[OFF] Paused. Press F8 to resume.")

keyboard.add_hotkey('F8', toggle_bot)

def to_mss_rect(region):
    return {
        "left": int(region[0]),
        "top": int(region[1]),
        "width": int(region[2]),
        "height": int(region[3])
    }

MSS_SPLASH = to_mss_rect(REGION_SPLASH_ZONE)
MSS_FLAT = to_mss_rect(REGION_FLAT_BIT)

def nuclear_glide(target_x, target_y):
    """
    Moves the mouse using DirectInput, one pixel at a time.
    """
    target_x, target_y = int(target_x), int(target_y)
    start_x, start_y = pydirectinput.position()
    
    diff_x = target_x - start_x
    diff_y = target_y - start_y
    dist = math.hypot(diff_x, diff_y)
    
    if dist == 0: return

    # Loop through the distance, calculating each pixel step
    for i in range(int(dist)):
        if not bot_running: break
        
        t = i / dist
        x = start_x + (diff_x * t)
        y = start_y + (diff_y * t)
        
        # pydirectinput MUST have integers
        pydirectinput.moveTo(int(x), int(y))
        
        # No sleep here. The code execution time is the "natural" delay.
        
    # Ensure we finish exactly on the target
    pydirectinput.moveTo(target_x, target_y)

def human_click(coords):
    """
    Glides to the coords using nuclear_glide, then clicks.
    """
    # 1. Travel to the spot pixel-by-pixel
    nuclear_glide(coords[0], coords[1])
    
    # 2. Perform the click
    pydirectinput.mouseDown()
    time.sleep(0.05) 
    pydirectinput.mouseUp()

def get_brightness_fast(monitor_rect):
    img = np.array(sct.grab(monitor_rect))
    return np.mean(img[:,:,:3])

def get_color_fast(monitor_rect):
    img = np.array(sct.grab(monitor_rect))
    return np.mean(img[:,:,:3], axis=(0,1))

def main():
    print("--- Full Nuclear Fishing Bot ---")
    print("All movements are pixel-by-pixel.")
    print("Press F8 to START/PAUSE.")
    
    cast_count = 0

    while True:
        if not bot_running:
            time.sleep(0.1)
            continue

        cast_count += 1
        print(f"\n--- Cast #{cast_count} ---")

        # --- STEP I: Click Fishing Spot ---
        if not bot_running: continue
        print("I. Clicking fishing spot...")
        human_click(COORDS_FISHING_CLICK)
        
        time.sleep(0.1) 

        # --- STEP II: Wait for Splash ---
        if not bot_running: continue
        print("II. Watching splash zone...")
        
        baseline_brightness = get_brightness_fast(MSS_SPLASH)
        splash_detected = False
        start_time = time.time()
        
        while not splash_detected:
            if not bot_running: break
            if time.time() - start_time > 45:
                print("   Timed out.")
                break 

            curr = get_brightness_fast(MSS_SPLASH)
            if abs(curr - baseline_brightness) > SPLASH_THRESHOLD:
                print("   Splash!")
                splash_detected = True

        if not splash_detected or not bot_running:
            continue 

        # --- STEP III: Hook the fish ---
        print("III. Hooking...")
        human_click(COORDS_FISHING_CLICK)
        
        # --- MOVEMENT: NUCLEAR GLIDE TO CATCH ---
        print("   Crawling to catch button...")
        # Note: We don't click yet, just move there
        nuclear_glide(COORDS_CATCH_BUTTON[0], COORDS_CATCH_BUTTON[1])
        
        # Tiny pause to let the game realize the mouse is there
        time.sleep(0.3)

        # --- STEP IV: Examine Flat Bit ---
        print("IV. High-speed monitoring...")
        baseline_color = get_color_fast(MSS_FLAT)
        catch_triggered = False
        mini_game_start = time.time()
        
        grab_screen = sct.grab
        pydirectinput.mouseDown()
        
        while not catch_triggered:
            if not bot_running: 
                pydirectinput.mouseUp()
                break
            
            if time.time() - mini_game_start > 15:
                pydirectinput.mouseUp()
                print("   Timed out.")
                break

            img = np.array(grab_screen(MSS_FLAT))
            curr_color = np.mean(img[:,:,:3], axis=(0,1))
            
            dist = np.linalg.norm(curr_color - baseline_color)
            
            if dist > COLOR_CHANGE_THRESHOLD:
                # 1. CLICK IMMEDIATELY
                pydirectinput.mouseUp()
                print(f"   CLICKED! (Diff: {dist:.2f})")
                
                # 2. RETRY LOGIC (Try 2 more times)
                for i in range(2):
                    # Small wait to let UI settle or bounce back
                    time.sleep(0.3) 
                    
                    # Check color again
                    check_img = np.array(grab_screen(MSS_FLAT))
                    check_color = np.mean(check_img[:,:,:3], axis=(0,1))
                    check_dist = np.linalg.norm(check_color - baseline_color)
                    
                    # If the distance is SMALL (check_dist < threshold), 
                    # it means the button matches the START color (baseline).
                    if check_dist < COLOR_CHANGE_THRESHOLD:
                        print(f"   Retry #{i+1} (Button didn't change)...")
                        pydirectinput.mouseDown()
                        time.sleep(0.05)
                        pydirectinput.mouseUp()
                    else:
                        print("   Catch verified (Button gone/changed).")
                        break
                
                catch_triggered = True
                time.sleep(2) 

        print("VI. Restarting...")
        time.sleep(1)

if __name__ == "__main__":
    main()

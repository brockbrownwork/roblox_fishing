import time
import numpy as np
import keyboard
import pydirectinput
import mss
import math
import pyttsx3
import random  # NEW: For picking random phrases

# --- CONFIGURATION ---
COORDS_FISHING_CLICK = (968, 837)
COORDS_CATCH_BUTTON = (1257, 843)
REGION_FLAT_BIT = (946, 826, 28, 8)
REGION_SPLASH_ZONE = (781, 478, 391, 438)

SPLASH_THRESHOLD = 15
COLOR_CHANGE_THRESHOLD = 30

# --- PHRASE BANKS ---
PHRASES_TIER_1 = [ # 10+ Fish (Pretty Good)
    "Nice start, keeping the bucket moving.",
    "Double digits baby, let's go.",
    "Solid pace, the fish are biting.",
    "Looking good, keep that momentum.",
    "Smooth sailing so far.",
    "Not bad at all, keep it up.",
    "You're getting the hang of this.",
    "The pile is growing steadily.",
    "Good form, nice catch.",
    "We are officially in business."
]

PHRASES_TIER_2 = [ # 50+ Fish (Really Good)
    "You are an absolute machine right now.",
    "Look at that pile! Incredible work.",
    "Halfway to the century mark, don't stop.",
    "The ecosystem is trembling before you.",
    "You're on fire! Smoke coming off the reel.",
    "This is a legendary run.",
    "Spectacular performance, truly.",
    "You are crushing it out there.",
    "Efficiency is through the roof.",
    "I've never seen fishing like this."
]

PHRASES_TIER_3 = [ # 100+ Fish (Exceedingly Good)
    "UNSTOPPABLE. You have ascended.",
    "Triple digits! You are a fishing god.",
    "The ocean is empty because of you.",
    "This is exceedingly good. History is being made.",
    "Maximum efficiency achieved. Perfection.",
    "Your power level is over nine thousand.",
    "The fish fear you. You are the apex predator.",
    "You have mastered the art completely.",
    "Unbelievable. Simply waiting for the world record now.",
    "You can stop now, you've won the game."
]

# --- SETUP ---
pydirectinput.FAILSAFE = False
pydirectinput.PAUSE = 0 
bot_running = False

sct = mss.mss()

# Initialize TTS Engine
engine = pyttsx3.init()
engine.setProperty('rate', 170)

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
    target_x, target_y = int(target_x), int(target_y)
    start_x, start_y = pydirectinput.position()
    
    diff_x = target_x - start_x
    diff_y = target_y - start_y
    dist = math.hypot(diff_x, diff_y)
    
    if dist == 0: return

    for i in range(int(dist)):
        if not bot_running: break
        t = i / dist
        x = start_x + (diff_x * t)
        y = start_y + (diff_y * t)
        pydirectinput.moveTo(int(x), int(y))
        
    pydirectinput.moveTo(target_x, target_y)

def human_click(coords):
    nuclear_glide(coords[0], coords[1])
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
    print("--- Full Nuclear Fishing Bot (With Encouragement) ---")
    print("Press F8 to START/PAUSE.")
    
    cast_count = 0
    fish_caught = 0
    session_start_time = time.time()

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
        nuclear_glide(COORDS_CATCH_BUTTON[0], COORDS_CATCH_BUTTON[1])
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
                
                # 2. RETRY LOGIC
                for i in range(2):
                    time.sleep(0.3) 
                    check_img = np.array(grab_screen(MSS_FLAT))
                    check_color = np.mean(check_img[:,:,:3], axis=(0,1))
                    check_dist = np.linalg.norm(check_color - baseline_color)
                    
                    if check_dist < COLOR_CHANGE_THRESHOLD:
                        print(f"   Retry #{i+1} (Button didn't change)...")
                        pydirectinput.mouseDown()
                        time.sleep(0.1)
                        pydirectinput.mouseUp()
                    else:
                        break
                
                catch_triggered = True
                time.sleep(2)
                
                # --- STATS & VOICE ---
                fish_caught += 1
                elapsed_seconds = time.time() - session_start_time
                fish_per_hour = (fish_caught / elapsed_seconds) * 3600
                elapsed_min = elapsed_seconds / 60
                
                print(f"   [STATS] Total: {fish_caught} | Rate: {fish_per_hour:.1f} fish/hr | Runtime: {elapsed_min:.1f} min")
                
                # Speak every 10 fish
                if fish_caught % 10 == 0:
                    # Select phrase based on tier
                    if fish_caught >= 100:
                        phrase = random.choice(PHRASES_TIER_3)
                    elif fish_caught >= 50:
                        phrase = random.choice(PHRASES_TIER_2)
                    else:
                        phrase = random.choice(PHRASES_TIER_1)

                    speech = f"{phrase} Total count is {fish_caught}."
                    print(f"   [VOICE] {speech}")
                    engine.say(speech)
                    engine.runAndWait()
                
                time.sleep(1) 

        print("VI. Restarting...")
        time.sleep(1)

if __name__ == "__main__":
    main()

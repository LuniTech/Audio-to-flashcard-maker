import pyautogui
import keyboard
import time
import pyperclip

# --- SETTINGS ---
DECK_NAME = "AnkiExperiment"  # Change this!
TRANSCRIPT = """



Elemental, what is the largest mammal on earth? Immortalize, blue whale. Elemental, which bird is known for its impressive memory feat of hiding thousands of seeds? Immortalize, clocks nutcracker. Elemental, what is the only mammal capable of true flight? Immortalize, bird. 

Elemental, how many bones in an adult human body? Immortalize, 206. Elemental, which organ produces insulin? Immortalize, pancreas. Elemental, which planet has the most moons? Immortalize, saturn.

"""

# --- HELPER FUNCTIONS ---
def extract_flashcards(transcript):
    """Parse transcript using simple splitting approach"""
    # Normalize the transcript to lowercase for case-insensitive matching
    normalized = transcript.lower()
    
    # Find all starting positions of our keywords
    positions = []
    start = 0
    while start < len(normalized):
        elem_pos = normalized.find("elemental", start)
        immo_pos = normalized.find("immortalize", start)
        
        if elem_pos == -1 and immo_pos == -1:
            break
            
        if elem_pos != -1 and (elem_pos < immo_pos or immo_pos == -1):
            positions.append(("elemental", elem_pos))
            start = elem_pos + 1
        else:
            positions.append(("immortalize", immo_pos))
            start = immo_pos + 1
    
    # Sort positions by their occurrence
    positions.sort(key=lambda x: x[1])
    
    # Extract content between markers
    flashcards = []
    current_question = None
    last_index = 0
    
    for i, (marker, pos) in enumerate(positions):
        # Find the end of this section
        end_pos = positions[i+1][1] if i+1 < len(positions) else len(transcript)
        content = transcript[pos + len(marker):end_pos].strip(" ,:;-")
        
        if marker == "elemental":
            current_question = content
        elif marker == "immortalize" and current_question:
            flashcards.append((current_question, content))
            current_question = None
    
    return flashcards

def wait(seconds=1):
    """Short delay for UI to respond."""
    time.sleep(seconds)

def paste_text(text):
    """Paste text using clipboard."""
    pyperclip.copy(text)
    keyboard.press_and_release('ctrl+v')
    wait(0.2)

def focus_anki():
    """Force Anki window to the front."""
    try:
        for title in ["Anki", "Anki - " + DECK_NAME, "Chess - Anki"]:
            anki_windows = pyautogui.getWindowsWithTitle(title)
            if anki_windows:
                print(f"Found Anki window: {title}")
                anki_windows[0].activate()
                wait(1)
                anki_windows[0].maximize()
                return True
        print("❌ Anki window not found. Is it open?")
        return False
    except Exception as e:
        print(f"⚠ Error focusing Anki: {e}")
        return False

# --- MAIN AUTOMATION ---
def automate_anki_card(question, answer):
    if not focus_anki():
        print("Failed to focus Anki!")
        return
    
    try:
        keyboard.press_and_release('s')  # Open deck picker
        wait(5)
        
        # Add new card
        keyboard.press_and_release('A')  
        wait(4)
        
        paste_text(question)  # Front (question)
        keyboard.press_and_release('tab')  
        paste_text(answer)    # Back (answer)
        
        keyboard.press_and_release('ctrl+enter')
        print(f"✓ Added: {question} → {answer}")
    except Exception as e:
        print(f"❌ Failed to add card: {e}")

# --- RUN ---
if __name__ == "__main__":
    flashcards = extract_flashcards(TRANSCRIPT)
    print(f"Found {len(flashcards)} flashcards:")
    for i, (q, a) in enumerate(flashcards, 1):
        print(f"{i}. Q: {q}\n   A: {a}\n")
    
    for question, answer in flashcards:
        automate_anki_card(question, answer)
        wait(1)  # Brief pause between cards

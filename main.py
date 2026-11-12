"""
What To Wear. Run from the repo root: python main.py
"""
from wear import menu

def main():
    try:
        menu.run()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye.")

if __name__ == "__main__":
    main()
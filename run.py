import sys

def check_modules():
    try:
        import requests
        import matplotlib
        import PyQt6
    except ModuleNotFoundError:
        print("Failed to import required modules. Please install the modules listed in requirements.txt:")
        print("    python -m pip install -r requirements.txt")
        quit()

if __name__ == "__main__":
    check_modules()

    from src.process import fetch_and_process
    from src.visualizer.network_visualizer import plot
    fetch_and_process(force="--force-download" in sys.argv)
    plot()

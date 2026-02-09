import subprocess
import os
import sys

def main():
    # Detect the absolute path of this folder
    root = os.path.dirname(os.path.abspath(__file__))
    python_exe = sys.executable # Uses the Python you are currently using
    
    print(f"🚀 GESTRIX: RUNNING FROM {root}")

    for i in range(1, 11):
        print(f"▶️ TRIAL {i}/10...")

        # Run scripts using their ABSOLUTE paths
        subprocess.run([python_exe, os.path.join(root, "m5_smart_nuke.py")], check=True)
        subprocess.run([python_exe, os.path.join(root, "m6_phi3.py")], check=True)
        
        # Validate using absolute path
        res = subprocess.run([python_exe, os.path.join(root, "m4_validator.py")], 
                             capture_output=True, text=True)
        
        if "PASS" in res.stdout:
            print("   ∟ Result: ✅ PASS")
        else:
            print("   ∟ Result: ❌ FAIL")

if __name__ == "__main__":
    main()
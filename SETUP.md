# NeoLab — Complete Setup Guide
# For someone with zero Python experience

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  STEP 1 — Install Python
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. Open your browser and go to:
       https://www.python.org/downloads/

2. Click the big yellow button:  "Download Python 3.12.x"

3. Run the installer.
   ┌─────────────────────────────────────────────────────────────┐
   │  ⚠ VERY IMPORTANT:                                         │
   │  On the first screen of the installer, check the box that  │
   │  says:  "Add python.exe to PATH"                           │
   │  Then click  "Install Now"                                  │
   └─────────────────────────────────────────────────────────────┘

4. When it says "Setup was successful", click Close.

5. Verify it worked:
   • Press  Windows + R,  type  cmd,  press Enter
   • In the black window, type:    python --version
   • You should see something like:   Python 3.12.3
   • If you see an error, restart your PC and try again.


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  STEP 2 — Get the NeoLab folder onto your computer
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Make sure you have the NeoLab folder with this structure:

    NeoLab/
    ├── main.py                   ← run this to start the app
    ├── requirements.txt
    ├── SETUP.md                  ← this file
    ├── core/
    │   ├── __init__.py
    │   └── interpreter.py
    └── ui/
        ├── __init__.py
        ├── theme.py
        ├── app.py
        └── widgets/
            ├── __init__.py
            ├── console.py
            ├── workspace.py
            ├── plot_panel.py
            ├── signal_toolbox.py
            ├── numerical_toolbox.py
            └── linalg_toolbox.py

Place the whole NeoLab folder somewhere easy to find,
e.g.  C:\Users\YourName\Desktop\NeoLab


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  STEP 3 — Install the required libraries  (do this only once)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. Open Command Prompt  (Windows + R → type cmd → Enter)

2. Navigate to the NeoLab folder.
   If it is on your Desktop, type:

       cd Desktop\NeoLab

   and press Enter.  You should see the path change to something like:
       C:\Users\YourName\Desktop\NeoLab>

3. Type this single command and press Enter:

       pip install PyQt6 numpy scipy matplotlib

4. Wait for everything to download and install.
   This may take 2–5 minutes depending on your internet speed.
   You will see a lot of text scrolling — that is normal.

5. When you see the cursor return (no more scrolling), it is done.


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  STEP 4 — Run NeoLab
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Method A — From Command Prompt  (recommended):
    1. Open Command Prompt
    2. Navigate to the NeoLab folder:    cd Desktop\NeoLab
    3. Type:    python main.py
    4. Press Enter.  The NeoLab window will open.

Method B — Double-click  (may not work on all systems):
    Right-click  main.py  →  "Open with"  →  Python


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  USING NEOLAB — Quick Demo Script for your Mentor
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Type these commands one by one in the Console tab.
Press Enter after each line.


--- Feature 1: Basic Mathematics & Variables ---

x = 5
y = x * pi
print(y)

A = array([[1,2],[3,4]])
print(det(A))


--- Feature 2: Matrix Operations ---

A = array([[4,2,1],[2,5,3],[1,3,6]])
print("Determinant:", det(A))
print("Inverse:\n", inv(A))
vals, vecs = eig(A)
print("Eigenvalues:", vals)


--- Feature 3: Signal Generation and Plotting ---

t = linspace(0, 1, 1000)
x = sin(2*pi*50*t) + 0.5*sin(2*pi*120*t)
plot(t, x)

(Switch to the Plot Window tab to see the graph)


--- Feature 4: FFT ---

F = fft(x)
freqs = fftfreq(len(t), 1/1000)
stem(freqs[:500], abs(F[:500])*2/1000)


--- Feature 5: 3D Plot ---

plot3d()


--- Feature 6: Toolboxes (from the menu or toolbar) ---

  Toolboxes → Signal Processing Toolbox
      • Generate a Chirp signal
      • Run FFT Analysis
      • Design a Butterworth Lowpass filter

  Toolboxes → Linear Algebra Toolbox
      • Load the "Symmetric 3×3" preset
      • Click "Eigenvalues" → see eigenvalue decomposition
      • Click "Heatmap" → see matrix visualisation

  Toolboxes → Numerical Analysis Toolbox
      • Select "Damped Oscillator" → click Solve ODE
      • See the phase portrait
      • Select "Lorenz System" → see the 3D chaotic attractor
      • Switch to Integration tab → compute ∫sin(x) dx from 0 to π


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  TROUBLESHOOTING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Problem:  "python is not recognized as a command"
Solution: Python was not added to PATH. Re-run the Python installer,
          choose "Modify", and check "Add to PATH".

Problem:  "No module named PyQt6"  (or numpy / scipy / matplotlib)
Solution: Run the pip install command again from inside the NeoLab folder.

Problem:  The window opens but looks wrong / crashes
Solution: Make sure ALL files are present and in the correct folders.
          The folder structure must match exactly what is shown in Step 2.

Problem:  pip install fails with a permission error
Solution: Run Command Prompt as Administrator:
          Start → search "cmd" → right-click → "Run as administrator"
          Then run:  pip install PyQt6 numpy scipy matplotlib

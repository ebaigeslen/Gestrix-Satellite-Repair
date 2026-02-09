import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

def generate_tcn_figure_corrected():
    # Setup the "NASA Technical" Style
    plt.style.use('default')
    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(12, 10), sharex=True)
    plt.subplots_adjust(hspace=0.4)
    
    # Simulation Params (Time in Minutes)
    t = np.linspace(0, 100, 500)
    
    # 1. Physics Layer (Sine Wave representing Elevation Angle)
    # Nominal Orbit
    elevation_nominal = 45 * np.sin(2 * np.pi * (t - 20) / 60)
    # Nuked Orbit (Phase Shifted by perturbation)
    elevation_nuked = 45 * np.sin(2 * np.pi * (t - 35) / 60)
    
    threshold = 15  # Minimum elevation for valid access
    
    # Helper to draw the "Physics" (Sine Wave)
    def draw_physics(ax, elevation_data, label_prefix):
        ax.plot(t, elevation_data, color='gray', linestyle='--', alpha=0.6, label='Orbital Elevation (deg)')
        ax.axhline(threshold, color='black', linewidth=0.8, linestyle=':')
        # Fill valid access windows (Green)
        ax.fill_between(t, elevation_data, threshold, where=(elevation_data >= threshold), 
                        color='green', alpha=0.1, label='Valid Physical Access Window')
        ax.set_ylabel("Elevation (°)", fontsize=9, fontweight='bold')
        ax.set_ylim(-10, 55)
        ax.grid(True, which='major', linestyle='-', alpha=0.3)

    # --- PANEL A: NOMINAL STATE ---
    draw_physics(ax1, elevation_nominal, "Nominal")
    
    # The "Plan" (Blue Bracket) - Perfectly Aligned
    # Window is approx t=25 to t=45
    ax1.barh(40, 20, left=25, height=8, color='#0077BE', alpha=0.9, label='Symbolic Plan [EST, LFT]', edgecolor='black')
    ax1.text(35, 40, "Trial T_PROC_026 (Nominal)", color='white', ha='center', va='center', fontweight='bold', fontsize=9)
    
    ax1.set_title("(A) NOMINAL STATE: Symbolic Plan Aligned with Physical Access", loc='left', fontsize=11, fontweight='bold')
    ax1.legend(loc='upper right', fontsize=8, frameon=True)

    # --- PANEL B: SMART NUKE (ADVERSARIAL PERTURBATION) ---
    draw_physics(ax2, elevation_nuked, "Perturbed")
    
    # The "Old Plan" (Blue) - Now Misaligned (Stuck in the past/void)
    # It sits at t=25-45, but the physics window has moved to t=40-60
    # We show the "Void" with Red Hatching
    rect = patches.Rectangle((25, 36), 20, 8, linewidth=1, edgecolor='red', facecolor='none', hatch='//')
    ax2.add_patch(rect)
    ax2.barh(40, 20, left=25, height=8, color='red', alpha=0.3, label='Invalidated Plan (Paralysis)')
    
    ax2.text(35, 40, "CONSTRAINT VIOLATION", color='darkred', ha='center', va='center', fontweight='bold', fontsize=8)
    ax2.annotate('Temporal Disjoint\n(Plan vs Physics)', xy=(35, 36), xytext=(35, 10),
                 arrowprops=dict(facecolor='red', shrink=0.05, width=1, headwidth=5),
                 ha='center', fontsize=8, color='red')

    ax2.set_title("(B) SMART NUKE: Adversarial Phase Shift & Logical Paralysis", loc='left', fontsize=11, fontweight='bold', color='darkred')

    # --- PANEL C: GESTRIX RECOVERY ---
    draw_physics(ax3, elevation_nuked, "Recovered")
    
    # Ghost of the old plan
    ax3.barh(40, 20, left=25, height=8, color='gray', alpha=0.2, edgecolor='gray', linestyle='--')
    
    # The "New Plan" (Gold) - Re-grounded to the new peak (t=40 to 60)
    ax3.barh(40, 20, left=40, height=8, color='#FFD700', alpha=0.9, label='Neuro-Symbolic Repair', edgecolor='black')
    ax3.text(50, 40, "RE-GROUNDED (PASS)", color='black', ha='center', va='center', fontweight='bold', fontsize=9)
    
    # Arrow showing the "Jump"
    ax3.annotate('', xy=(40, 44), xytext=(30, 44),
                 arrowprops=dict(facecolor='black', shrink=0.05, width=2, headwidth=8, connectionstyle="arc3,rad=-0.3"))
    ax3.text(35, 48, "Heuristic Search >", ha='center', fontsize=8, fontstyle='italic')

    # CORRECTED TITLE: GESTRIX RECOVERY
    ax3.set_title("(C) GESTRIX RECOVERY: Neuro-Symbolic Re-Grounding of TCN", loc='left', fontsize=11, fontweight='bold', color='darkgreen')
    ax3.set_xlabel("Universal Time (UTC Minutes) / Orbital Phase", fontweight='bold')
    
    # Save
    filename = "figure3_tcn_evolution_corrected.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"✅ Figure Generated: {filename}")
    plt.show()

if __name__ == "__main__":
    generate_tcn_figure_corrected()
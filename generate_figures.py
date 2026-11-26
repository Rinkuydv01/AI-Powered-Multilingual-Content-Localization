import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

# Set standard font family
plt.rcParams['font.sans-serif'] = 'Helvetica', 'Arial', 'DejaVu Sans'
plt.rcParams['font.family'] = 'sans-serif'

def create_workflow_diagram():
    fig, ax = plt.subplots(figsize=(12, 6.5), dpi=300)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.5)
    ax.axis('off')

    # Color palette
    c_primary = '#1E3A8A'    # Deep Blue
    c_secondary = '#0D9488'  # Teal
    c_accent = '#D97706'     # Amber
    c_box = '#F8FAFC'        # Soft grey
    c_border = '#334155'     # Slate
    c_highlight = '#EFF6FF'  # Light blue

    # Title
    ax.text(6, 6.1, "Multi-Stage Localization Workflow Pipeline", 
            ha='center', va='center', fontsize=14, fontweight='bold', color='#0F172A')

    # Define stages
    stages_row1 = [
        ("Stage 1", "Content Upload\n& Extraction\n(PDF/DOCX/PPTX)", 1.2, 4.3),
        ("Stage 2", "Content\nPreprocessing\n& Chunking", 3.6, 4.3),
        ("Stage 3", "Language\nDetection &\nRouting", 6.0, 4.3),
        ("Stage 4", "Core Translation\nEngine\n(IndicTrans2)", 8.4, 4.3),
        ("Stage 5", "Terminology\nConsistency Agent\n(RAG & Glossary)", 10.8, 4.3),
    ]

    stages_row2 = [
        ("Stage 9", "Final Document\nGeneration &\nExport", 1.2, 1.8),
        ("Stage 8", "Human-in-the-Loop\nReview &\nFeedback Portal", 4.4, 1.8),
        ("Stage 7", "Quality\nEvaluation\n(BLEU/chrF/COMET)", 7.6, 1.8),
        ("Stage 6", "Cultural Adaptation\nReviewer Agent\n(Pedagogical LLM)", 10.8, 1.8),
    ]

    box_w, box_h = 2.0, 1.3

    for st_num, st_name, x, y in stages_row1:
        # Draw box
        rect = patches.FancyBboxPatch((x - box_w/2, y - box_h/2), box_w, box_h,
                                      boxstyle="round,pad=0.08,rounding_size=0.15",
                                      linewidth=1.5, edgecolor=c_primary, facecolor=c_highlight)
        ax.add_patch(rect)
        # Header banner
        header_rect = patches.FancyBboxPatch((x - box_w/2, y + box_h/2 - 0.35), box_w, 0.35,
                                            boxstyle="round,pad=0.02,rounding_size=0.08",
                                            linewidth=0, facecolor=c_primary)
        ax.add_patch(header_rect)
        ax.text(x, y + box_h/2 - 0.18, st_num, ha='center', va='center', 
                fontsize=8.5, fontweight='bold', color='white')
        ax.text(x, y - 0.12, st_name, ha='center', va='center', 
                fontsize=7.8, color='#1E293B', multialignment='center')

    # Row 1 forward arrows
    for i in range(len(stages_row1) - 1):
        x1 = stages_row1[i][2] + box_w/2
        x2 = stages_row1[i+1][2] - box_w/2
        y = stages_row1[i][3]
        ax.annotate('', xy=(x2, y), xytext=(x1, y),
                    arrowprops=dict(arrowstyle="-|>", color=c_primary, lw=2, mutation_scale=14))

    for st_num, st_name, x, y in stages_row2:
        # Draw box
        face = '#ECFDF5' if 'Human' in st_name or 'Final' in st_name else c_highlight
        border = c_secondary if 'Human' in st_name or 'Final' in st_name else c_primary
        rect = patches.FancyBboxPatch((x - box_w/2, y - box_h/2), box_w, box_h,
                                      boxstyle="round,pad=0.08,rounding_size=0.15",
                                      linewidth=1.5, edgecolor=border, facecolor=face)
        ax.add_patch(rect)
        # Header banner
        h_color = c_secondary if 'Human' in st_name or 'Final' in st_name else c_primary
        header_rect = patches.FancyBboxPatch((x - box_w/2, y + box_h/2 - 0.35), box_w, 0.35,
                                            boxstyle="round,pad=0.02,rounding_size=0.08",
                                            linewidth=0, facecolor=h_color)
        ax.add_patch(header_rect)
        ax.text(x, y + box_h/2 - 0.18, st_num, ha='center', va='center', 
                fontsize=8.5, fontweight='bold', color='white')
        ax.text(x, y - 0.12, st_name, ha='center', va='center', 
                fontsize=7.8, color='#1E293B', multialignment='center')

    # Arrow from Stage 5 down to Stage 6
    ax.annotate('', xy=(10.8, 1.8 + box_h/2), xytext=(10.8, 4.3 - box_h/2),
                arrowprops=dict(arrowstyle="-|>", color=c_primary, lw=2, mutation_scale=14))

    # Row 2 backward arrows (Stage 6 -> Stage 7 -> Stage 8 -> Stage 9)
    for i in range(len(stages_row2) - 1, 0, -1):
        x1 = stages_row2[i][2] - box_w/2
        x2 = stages_row2[i-1][2] + box_w/2
        y = stages_row2[i][3]
        ax.annotate('', xy=(x2, y), xytext=(x1, y),
                    arrowprops=dict(arrowstyle="-|>", color=c_secondary if i <= 2 else c_primary, 
                                    lw=2, mutation_scale=14))

    # Feedback loop arrow from Stage 8 back to Knowledge / Stage 5
    ax.annotate('Human Corrections & Term Updates', 
                xy=(10.0, 3.5), xytext=(5.6, 2.7),
                ha='center', va='center', fontsize=7.5, fontweight='bold', color=c_accent,
                arrowprops=dict(arrowstyle="->", color=c_accent, lw=1.5, ls='--',
                                connectionstyle="arc3,rad=-0.25"))

    plt.tight_layout()
    plt.savefig('workflow_diagram.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Saved workflow_diagram.png")

def create_architecture_diagram():
    fig, ax = plt.subplots(figsize=(13, 8.5), dpi=300)
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 8.5)
    ax.axis('off')

    c_navy = '#1E3A8A'
    c_blue = '#2563EB'
    c_teal = '#0D9488'
    c_purple = '#7C3AED'
    c_slate = '#475569'
    c_green = '#059669'
    c_orange = '#D97706'
    
    # Title
    ax.text(6.5, 8.1, "System Architecture: AI-Powered Multilingual Content Localization Engine", 
            ha='center', va='center', fontsize=13.5, fontweight='bold', color='#0F172A')

    # Draw 4 main functional tiers
    # Tier 1: User & Interface Tier (Top left)
    # Tier 2: Ingestion & Document Processing Tier
    # Tier 3: Core AI & Agentic Processing Engine
    # Tier 4: Knowledge, RAG & Feedback Tier (Bottom)
    
    # Tier boxes (Backgrounds)
    tiers = [
        ("Presentation & Review Interface (React.js UI)", 0.5, 5.4, 3.5, 2.3, '#F0F9FF', c_blue),
        ("Document Ingestion & Preprocessing Tier", 4.3, 5.4, 4.0, 2.3, '#F8FAFC', c_slate),
        ("Document Generation & Export Tier", 8.6, 5.4, 3.9, 2.3, '#ECFDF5', c_green),
        ("Agentic Multilingual Orchestration Engine (FastAPI & LangGraph)", 0.5, 2.6, 12.0, 2.5, '#FAF5FF', c_purple),
        ("Shared Knowledge, Persistence & Evaluation Layer (PostgreSQL + pgvector)", 0.5, 0.4, 12.0, 1.9, '#FFFBEB', c_orange),
    ]

    for label, x, y, w, h, bg, border in tiers:
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1,rounding_size=0.15",
                                      linewidth=1.2, edgecolor=border, facecolor=bg)
        ax.add_patch(rect)
        ax.text(x + w/2, y + h - 0.22, label, ha='center', va='center',
                fontsize=8.5, fontweight='bold', color=border)

    # Sub-components in Presentation Tier
    p_boxes = [
        ("Instructor / Admin Upload Portal", 0.7, 6.4, 3.1, 0.45),
        ("Bilingual Side-by-Side Reviewer", 0.7, 5.75, 3.1, 0.45),
    ]
    for text, x, y, w, h in p_boxes:
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.05",
                                      linewidth=1, edgecolor='#CBD5E1', facecolor='white')
        ax.add_patch(rect)
        ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=7.5, color='#1E293B')

    # Sub-components in Ingestion Tier
    ing_boxes = [
        ("Multi-Format Parser (PDF, DOCX, PPTX)", 4.5, 6.4, 3.6, 0.45),
        ("Structure Extractor (Heads, Tables, Figs)", 4.5, 5.75, 3.6, 0.45),
    ]
    for text, x, y, w, h in ing_boxes:
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.05",
                                      linewidth=1, edgecolor='#CBD5E1', facecolor='white')
        ax.add_patch(rect)
        ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=7.5, color='#1E293B')

    # Sub-components in Export Tier
    exp_boxes = [
        ("Format Reconstructor & Style Mapper", 8.8, 6.4, 3.5, 0.45),
        ("Export Engine (Localized PDF/DOCX)", 8.8, 5.75, 3.5, 0.45),
    ]
    for text, x, y, w, h in exp_boxes:
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.05",
                                      linewidth=1, edgecolor='#CBD5E1', facecolor='white')
        ax.add_patch(rect)
        ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=7.5, color='#1E293B')

    # Agentic Engine sub-components (Tier 4)
    agent_boxes = [
        ("LangGraph State Orchestrator", 0.8, 3.8, 2.6, 0.8, '#E0E7FF', '#4338CA'),
        ("Stage A: Base MT\n(IndicTrans2 1B)", 3.7, 3.8, 2.6, 0.8, '#EFF6FF', '#2563EB'),
        ("Stage B: Terminology\nConsistency Agent", 6.6, 3.8, 2.7, 0.8, '#F0FDFA', '#0D9488'),
        ("Stage C: Cultural Adaptation\nReviewer Agent", 9.6, 3.8, 2.7, 0.8, '#FEF3C7', '#D97706'),
    ]
    for text, x, y, w, h, bg, border in agent_boxes:
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.1",
                                      linewidth=1.2, edgecolor=border, facecolor=bg)
        ax.add_patch(rect)
        ax.text(x + w/2, y + h/2, text, ha='center', va='center', 
                fontsize=7.5, fontweight='bold', color=border, multialignment='center')

    # Knowledge Layer sub-components (Bottom)
    k_boxes = [
        ("Domain Technical Glossaries\n(MSDE / NCVT Trades)", 0.8, 0.65, 3.5, 1.1),
        ("Course Context Vector Store\n(pgvector Dense Embeddings)", 4.7, 0.65, 3.6, 1.1),
        ("Automated Quality Evaluation\n(chrF++, BLEU, COMET Engine)", 8.7, 0.65, 3.6, 1.1),
    ]
    for text, x, y, w, h in k_boxes:
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.08",
                                      linewidth=1, edgecolor='#D97706', facecolor='#FEF9C3')
        ax.add_patch(rect)
        ax.text(x + w/2, y + h/2, text, ha='center', va='center', 
                fontsize=7.8, fontweight='bold', color='#92400E', multialignment='center')

    # Connecting Arrows
    # UI upload -> Ingestion
    ax.annotate('', xy=(4.3, 6.5), xytext=(3.8, 6.5),
                arrowprops=dict(arrowstyle="->", color=c_blue, lw=1.5))
    # Ingestion -> LangGraph Orchestrator
    ax.annotate('', xy=(2.1, 4.6), xytext=(5.5, 5.4),
                arrowprops=dict(arrowstyle="->", color=c_purple, lw=1.5, connectionstyle="arc3,rad=-0.1"))
    # Orchestrator -> IndicTrans2 -> Terminology Agent -> Cultural Agent
    ax.annotate('', xy=(3.7, 4.2), xytext=(3.4, 4.2),
                arrowprops=dict(arrowstyle="->", color=c_purple, lw=1.5))
    ax.annotate('', xy=(6.6, 4.2), xytext=(6.3, 4.2),
                arrowprops=dict(arrowstyle="->", color=c_teal, lw=1.5))
    ax.annotate('', xy=(9.6, 4.2), xytext=(9.3, 4.2),
                arrowprops=dict(arrowstyle="->", color=c_orange, lw=1.5))
    
    # Bi-directional arrows with Knowledge Layer
    ax.annotate('', xy=(7.9, 3.8), xytext=(2.5, 1.75),
                arrowprops=dict(arrowstyle="<->", color='#059669', lw=1.3, ls=':'))
    ax.annotate('', xy=(8.0, 3.8), xytext=(6.5, 1.75),
                arrowprops=dict(arrowstyle="<->", color='#059669', lw=1.3, ls=':'))

    # Pipeline output to Human Review & Export
    ax.annotate('', xy=(10.5, 2.6), xytext=(10.5, 1.75),
                arrowprops=dict(arrowstyle="->", color=c_purple, lw=1.5))
    ax.annotate('Evaluated Chunks', xy=(2.3, 5.4), xytext=(2.3, 4.6),
                ha='center', va='center', fontsize=7, color=c_blue,
                arrowprops=dict(arrowstyle="->", color=c_blue, lw=1.5))
    ax.annotate('Approved Final', xy=(8.6, 6.1), xytext=(3.8, 6.1),
                ha='center', va='center', fontsize=7, color=c_green,
                arrowprops=dict(arrowstyle="->", color=c_green, lw=1.5))

    plt.tight_layout()
    plt.savefig('architecture_diagram.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Saved architecture_diagram.png")

def create_gantt_diagram():
    fig, ax = plt.subplots(figsize=(11, 4.8), dpi=300)
    
    phases = [
        "Phase 1: Literature Review & Requirements",
        "Phase 2: Corpus Curation & Architecture",
        "Phase 3: Model Setup & Baseline Pipeline",
        "Phase 4: Agentic Workflow & Memory Impl.",
        "Phase 5: Evaluation Suite & HITL Portal",
        "Phase 6: Verification, Tuning & Documentation",
    ]
    
    start_weeks = [1, 3, 5, 7, 10, 12]
    durations =   [2, 2, 2, 3, 2,  3]  # spans up to week 14
    colors = ['#3B82F6', '#0D9488', '#6366F1', '#8B5CF6', '#EC4899', '#10B981']

    y_pos = np.arange(len(phases))
    
    # Invert y axis so Phase 1 is at top
    ax.barh(y_pos, durations, left=start_weeks, align='center', color=colors, height=0.55, edgecolor='#1E293B', alpha=0.85)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(phases, fontsize=8.5, fontweight='bold', color='#1E293B')
    ax.invert_yaxis()
    
    ax.set_xlabel("Project Duration (Weeks 1 to 14)", fontsize=9.5, fontweight='bold', color='#0F172A', labelpad=10)
    ax.set_xlim(0.5, 14.5)
    ax.set_xticks(range(1, 15))
    ax.set_xticklabels([f"W{i}" for i in range(1, 15)], fontsize=8)
    
    ax.grid(axis='x', linestyle='--', alpha=0.4, color='#94A3B8')
    ax.set_title("14-Week Academic Project Implementation Timeline", fontsize=12, fontweight='bold', pad=12, color='#0F172A')

    # Annotate milestones
    milestones = [
        (2.8, 0, "Synopsis Finalized"),
        (4.8, 1, "Corpus & Glossaries Built"),
        (6.8, 2, "IndicTrans2 Integrated"),
        (9.8, 3, "Multi-Agent System Ready"),
        (11.8, 4, "HITL & Evaluation Benchmarked"),
        (14.2, 5, "Final Submission & Demo"),
    ]
    for x, y, label in milestones:
        ax.text(x, y + 0.35, f"[{label}]", fontsize=7, color='#B91C1C', fontweight='bold', va='center')

    plt.tight_layout()
    plt.savefig('timeline_diagram.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Saved timeline_diagram.png")

if __name__ == '__main__':
    create_workflow_diagram()
    create_architecture_diagram()
    create_gantt_diagram()

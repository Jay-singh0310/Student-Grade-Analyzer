import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# ─────────────────────────────────────────────
#  GRADE & PASS/FAIL LOGIC
# ─────────────────────────────────────────────

def assign_grade(avg):
    if avg >= 90:   return 'A+'
    elif avg >= 80: return 'A'
    elif avg >= 70: return 'B'
    elif avg >= 60: return 'C'
    elif avg >= 50: return 'D'
    elif avg >= 40: return 'E'
    else:           return 'F'

def pass_fail(avg):
    return 'Pass' if avg >= 40 else 'Fail'

# ─────────────────────────────────────────────
#  INPUT: ONE STUDENT
# ─────────────────────────────────────────────

def input_student():
    print("\n--- Enter Student Details ---")
    name = input("Student Name : ").strip()

    subjects = []
    print("Enter subjects and marks (type 'done' when finished)")
    print("Marks can be multiple values separated by commas e.g. 78, 85, 90\n")

    while True:
        subject = input("  Subject name (or 'done') : ").strip().strip("'\"")
        if subject.lower() == 'done':
            if len(subjects) == 0:
                print("  Please enter at least one subject.")
                continue
            break
        marks_input = input(f"  Marks for {subject}       : ").strip()
        try:
            marks = [float(m.strip()) for m in marks_input.split(',')]
            if any(m < 0 or m > 100 for m in marks):
                print("  Marks must be between 0 and 100. Try again.")
                continue
            subjects.append((subject, marks))
        except ValueError:
            print("  Invalid input. Enter numbers separated by commas.")

    return name, subjects

# ─────────────────────────────────────────────
#  BUILD DATAFRAME FOR ONE STUDENT
# ─────────────────────────────────────────────

def build_student_df(name, subjects):
    rows = []
    for subject, marks in subjects:
        avg = round(np.mean(marks), 2)
        rows.append({
            'Student'  : name,
            'Subject'  : subject,
            'Marks'    : ', '.join(str(m) for m in marks),
            'Average'  : avg,
            'Grade'    : assign_grade(avg),
            'Status'   : pass_fail(avg)
        })
    return pd.DataFrame(rows)

# ─────────────────────────────────────────────
#  PRINT REPORT FOR ONE STUDENT
# ─────────────────────────────────────────────

def print_student_report(df, name):
    print(f"\n{'='*55}")
    print(f"  REPORT CARD — {name.upper()}")
    print(f"{'='*55}")
    print(df[['Subject', 'Average', 'Grade', 'Status']].to_string(index=False))
    print(f"{'='*55}")
    print(f"  Overall Average : {df['Average'].mean():.2f}")
    best = df.loc[df['Average'].idxmax()]
    weak = df.loc[df['Average'].idxmin()]
    print(f"  Best Subject    : {best['Subject']} ({best['Average']})")
    print(f"  Weak Subject    : {weak['Subject']} ({weak['Average']})")
    pass_count = (df['Status'] == 'Pass').sum()
    print(f"  Pass Rate       : {pass_count}/{len(df)} subjects")
    print(f"{'='*55}")

# ─────────────────────────────────────────────
#  BAR CHART FOR ONE STUDENT
# ─────────────────────────────────────────────

def plot_student_chart(df, name):
    colors = []
    for avg in df['Average']:
        if avg >= 80:   colors.append('#4CAF50')   # green  — good
        elif avg >= 60: colors.append('#2196F3')   # blue   — average
        elif avg >= 40: colors.append('#FF9800')   # orange — just pass
        else:           colors.append('#F44336')   # red    — fail

    plt.figure(figsize=(10, 5))
    bars = plt.bar(df['Subject'], df['Average'], color=colors, edgecolor='white', linewidth=0.8)

    # Value labels on top of each bar
    for bar, avg in zip(bars, df['Average']):
        plt.text(bar.get_x() + bar.get_width() / 2,
                 bar.get_height() + 0.8,
                 f'{avg:.1f}',
                 ha='center', va='bottom', fontsize=10, fontweight='bold')

    plt.axhline(y=40, color='red',   linestyle='--', linewidth=1.2, label='Pass line (40)')
    plt.axhline(y=df['Average'].mean(), color='gray', linestyle=':', linewidth=1.2,
                label=f"Avg ({df['Average'].mean():.1f})")

    plt.title(f'Subject-wise Performance — {name}', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Subject',  fontsize=11)
    plt.ylabel('Average Marks', fontsize=11)
    plt.ylim(0, 110)
    plt.xticks(rotation=20, ha='right')
    plt.legend()
    plt.tight_layout()
    plt.savefig(f'{name}_chart.png', dpi=150)
    plt.show()
    print(f"  Chart saved as '{name}_chart.png'")

# ─────────────────────────────────────────────
#  CLASS-WIDE BAR CHART
# ─────────────────────────────────────────────

def plot_class_chart(class_df):
    summary = class_df.groupby('Student')['Average'].mean().sort_values(ascending=False)

    colors = ['#4CAF50' if avg >= 40 else '#F44336' for avg in summary.values]

    plt.figure(figsize=(10, 5))
    bars = plt.bar(summary.index, summary.values, color=colors, edgecolor='white', linewidth=0.8)

    for bar, avg in zip(bars, summary.values):
        plt.text(bar.get_x() + bar.get_width() / 2,
                 bar.get_height() + 0.5,
                 f'{avg:.1f}',
                 ha='center', va='bottom', fontsize=10, fontweight='bold')

    plt.axhline(y=summary.mean(), color='gray', linestyle=':', linewidth=1.2,
                label=f"Class Avg ({summary.mean():.1f})")
    plt.axhline(y=40, color='red', linestyle='--', linewidth=1.2, label='Pass line (40)')

    plt.title('Class Overview — Overall Average per Student', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Student', fontsize=11)
    plt.ylabel('Overall Average', fontsize=11)
    plt.ylim(0, 110)
    plt.xticks(rotation=20, ha='right')
    plt.legend()
    plt.tight_layout()
    plt.savefig('class_chart.png', dpi=150)
    plt.show()
    print("  Class chart saved as 'class_chart.png'")

# ─────────────────────────────────────────────
#  CLASS SUMMARY REPORT
# ─────────────────────────────────────────────

def print_class_summary(class_df):
    print(f"\n{'='*55}")
    print("  CLASS SUMMARY REPORT")
    print(f"{'='*55}")

    summary = class_df.groupby('Student')['Average'].mean().round(2)
    summary_df = summary.reset_index()
    summary_df.columns = ['Student', 'Overall Avg']
    summary_df['Grade']  = summary_df['Overall Avg'].apply(assign_grade)
    summary_df['Status'] = summary_df['Overall Avg'].apply(pass_fail)
    summary_df = summary_df.sort_values('Overall Avg', ascending=False).reset_index(drop=True)
    summary_df.index += 1  # rank starts at 1

    print(summary_df.to_string())
    print(f"\n  Total Students  : {len(summary_df)}")
    print(f"  Class Average   : {summary_df['Overall Avg'].mean():.2f}")
    topper = summary_df.iloc[0]
    print(f"  Class Topper    : {topper['Student']} ({topper['Overall Avg']})")
    pass_pct = (summary_df['Status'] == 'Pass').mean() * 100
    print(f"  Class Pass Rate : {pass_pct:.0f}%")
    print(f"{'='*55}")

# ─────────────────────────────────────────────
#  SAVE TO CSV
# ─────────────────────────────────────────────

def save_to_csv(class_df):
    filename = 'class_results.csv'
    class_df.to_csv(filename, index=False)
    print(f"\n  Results saved to '{filename}' ✓")

# ─────────────────────────────────────────────
#  MAIN PROGRAM
# ─────────────────────────────────────────────

def main():
    print("\n" + "="*55)
    print("     STUDENT GRADE ANALYZER — CLASS EDITION")
    print("="*55)

    all_data = []   # holds DataFrames of all students

    while True:
        name, subjects = input_student()
        df = build_student_df(name, subjects)
        all_data.append(df)

        print_student_report(df, name)
        plot_student_chart(df, name)

        again = input("\nAdd another student? (yes / no) : ").strip().lower()
        if again != 'yes':
            break

    # Combine all students into one DataFrame
    class_df = pd.concat(all_data, ignore_index=True)

    if len(all_data) > 1:
        print_class_summary(class_df)
        plot_class_chart(class_df)

    save_to_csv(class_df)
    print("\n  Done! Thank you.\n")

# ─────────────────────────────────────────────
if __name__ == '__main__':
    main()

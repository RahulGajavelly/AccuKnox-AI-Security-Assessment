import requests
import matplotlib.pyplot as plt

# Step 1: Define the external REST API URL and output chart filename
API_URL = "https://jsonplaceholder.typicode.com/users"
CHART_FILENAME = "student_scores_chart.png"

# Deterministic test scores mapped to student IDs 1 through 10
SAMPLE_SCORES = {
    1: 88,
    2: 76,
    3: 92,
    4: 65,
    5: 81,
    6: 95,
    7: 73,
    8: 84,
    9: 90,
    10: 78,
}


def fetch_student_scores(url):
    """Fetches student names from the API and pairs them with test scores."""
    print(f"Fetching student data from API: {url} ...")
    response = requests.get(url, timeout=15)
    response.raise_for_status()

    users = response.json()
    students = []

    for user in users:
        student_id = user.get("id")
        # Use only the first name so the bar chart labels stay clean and readable
        first_name = user.get("name", "Student").split()[0]
        score = SAMPLE_SCORES.get(student_id, 75)
        students.append({"name": first_name, "score": score})

    print(f"Successfully fetched data for {len(students)} students.\n")
    return students


def calculate_average(students):
    """Calculates the average test score across all students."""
    total_score = sum(student["score"] for student in students)
    average_score = total_score / len(students)
    return average_score


def display_summary(students, average_score):
    """Prints a neat table of student scores and the average in the terminal."""
    print("=" * 40)
    print(f"{'Student Name':<22} | {'Test Score':<10}")
    print("=" * 40)
    for student in students:
        print(f"{student['name']:<22} | {student['score']:<10}")
    print("=" * 40)
    print(f"{'Average Score':<22} | {average_score:.2f}")
    print("=" * 40)


def create_bar_chart(students, average_score, filename):
    """Creates, saves, and displays a bar chart of student test scores."""
    names = [student["name"] for student in students]
    scores = [student["score"] for student in students]

    plt.figure(figsize=(10, 6))
    bars = plt.bar(names, scores, color="#4A90E2", edgecolor="black", width=0.6)

    # Add a dashed red line showing the average score
    plt.axhline(
        average_score,
        color="red",
        linestyle="--",
        linewidth=2,
        label=f"Average Score ({average_score:.2f})",
    )

    # Place the exact score number on top of each bar
    for bar in bars:
        height = bar.get_height()
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            height + 1.5,
            f"{height}",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )

    # Chart titles and labels
    plt.title("Student Test Scores", fontsize=16, fontweight="bold", pad=15)
    plt.xlabel("Student", fontsize=12)
    plt.ylabel("Score (out of 100)", fontsize=12)
    plt.ylim(0, 110)
    plt.xticks(rotation=30, ha="right")
    plt.legend()
    plt.tight_layout()

    # Save the chart as an image file before showing it
    plt.savefig(filename, dpi=150)
    print(f"\nBar chart saved successfully as '{filename}'.")

    # Display the chart window on screen
    plt.show()


if __name__ == "__main__":
    try:
        student_data = fetch_student_scores(API_URL)
        avg_score = calculate_average(student_data)
        display_summary(student_data, avg_score)
        create_bar_chart(student_data, avg_score, CHART_FILENAME)
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data from API: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
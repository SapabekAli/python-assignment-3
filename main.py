import os
import csv
import json


class FileManager:
    def __init__(self, filename):
        self.filename = filename

    def check_file(self):
        print("Checking file...")
        if os.path.exists(self.filename):
            print(f"File found: {self.filename}")
            return True
        else:
            print(f"Error: {self.filename} not found. Please download the file from LMS.")
            return False

    def create_output_folder(self, folder='output'):
        print("Checking output folder...")
        if not os.path.exists(folder):
            os.makedirs(folder)
            print(f"Output folder created: {folder}/")
        else:
            print(f"Output folder already exists: {folder}/")


class DataLoader:
    def __init__(self, filename):
        self.filename = filename
        self.students = []

    def load(self):
        print("Loading data...")
        try:
            with open(self.filename, encoding='utf-8') as f:
                reader = csv.DictReader(f)
                self.students = list(reader)
            print(f"Data loaded successfully: {len(self.students)} students")
        except FileNotFoundError:
            print(f"Error: File '{self.filename}' not found. Please check the filename.")
        except Exception as e:
            print(f"Error: {e}")
        return self.students

    def preview(self, n=5):
        print(f"First {n} rows:")
        print("-" * 30)
        for s in self.students[:n]:
            print(
                f"{s.get('student_id')} | {s.get('age')} | {s.get('gender')} | {s.get('country')} | GPA: {s.get('GPA')}")
        print("-" * 30)


class DataAnalyser:
    def __init__(self, students):
        self.students = students
        self.result = {}
        self.extra_stats = {}

    def analyse(self):
        country_counts = {}
        valid_students = []

        for s in self.students:
            try:
                float(s['GPA'])
                if s.get('class_attendance_percent') != '':
                    float(s.get('class_attendance_percent', 0))
                valid_students.append(s)
            except ValueError:
                print(f"Warning: could not convert value for student {s.get('student_id')} — skipping row.")
                continue

            country = s.get('country', 'Unknown')
            if country in country_counts:
                country_counts[country] += 1
            else:
                country_counts[country] = 1

        top_3 = sorted(country_counts.items(), key=lambda x: x[1], reverse=True)[:3]

        self.result = {
            "analysis": "Country Analysis",
            "total_students": len(self.students),
            "total_countries": len(country_counts),
            "top_3_countries": [{"country": c, "count": n} for c, n in top_3],
            "all_countries": country_counts
        }

        high_gpa = list(filter(lambda s: float(s['GPA']) > 3.5, valid_students))
        gpa_values = list(map(lambda s: float(s['GPA']), valid_students))
        good_attendance = list(filter(
            lambda s: s.get('class_attendance_percent') != '' and float(s.get('class_attendance_percent', 0)) > 90,
            valid_students))

        self.extra_stats = {
            "high_gpa_count": len(high_gpa),
            "gpa_preview": gpa_values[:5],
            "good_attendance_count": len(good_attendance)
        }
        return self.result

    def print_results(self):
        print("-" * 30)
        print("Country Analysis")
        print("-" * 30)
        print(f"Total students  : {self.result['total_students']}")
        print(f"Total countries : {self.result['total_countries']}")
        print("-" * 30)
        print("Top 3 Countries:")
        for i, item in enumerate(self.result['top_3_countries'], 1):
            print(f"  {i}. {item['country']} : {item['count']}")
        print("-" * 30)

        print("Lambda / Map / Filter")
        print("-" * 30)
        print(f"GPA > 3.5 : {self.extra_stats['high_gpa_count']}")
        print(f"GPA values (first 5) : {self.extra_stats['gpa_preview']}")
        print(f"class_attendance_percent > 90 : {self.extra_stats['good_attendance_count']}")
        print("-" * 30)


class ResultSaver:
    def __init__(self, result, output_path):
        self.result = result
        self.output_path = output_path

    def save_json(self):
        try:
            os.makedirs(os.path.dirname(self.output_path), exist_ok=True)
            with open(self.output_path, 'w', encoding='utf-8') as f:
                json.dump(self.result, f, indent=4)
            print(f"Result saved to {self.output_path}")
        except Exception as e:
            print(f"Error saving file: {e}")


if __name__ == "__main__":
    fm = FileManager('students.csv')
    if not fm.check_file():
        print('Stopping program.')
        exit()
    fm.create_output_folder()

    dl = DataLoader('students.csv')
    dl.load()
    dl.preview()

    analyser = DataAnalyser(dl.students)
    analyser.analyse()
    analyser.print_results()

    saver = ResultSaver(analyser.result, 'output/result.json')
    saver.save_json()

    dl_test = DataLoader('wrong_file.csv')
    dl_test.load()
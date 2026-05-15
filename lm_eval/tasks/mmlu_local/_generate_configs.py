import os
import yaml

DATA_DIR = "/home/bruce_ultra/data/workspace/Quantization_Optimization/opencompass/data/mmlu"
TASKS_DIR = os.path.dirname(os.path.abspath(__file__))

SUBJECTS = {
    "abstract_algebra": "stem",
    "anatomy": "stem",
    "astronomy": "stem",
    "business_ethics": "other",
    "clinical_knowledge": "other",
    "college_biology": "stem",
    "college_chemistry": "stem",
    "college_computer_science": "stem",
    "college_mathematics": "stem",
    "college_medicine": "other",
    "college_physics": "stem",
    "computer_security": "stem",
    "conceptual_physics": "stem",
    "econometrics": "social_sciences",
    "electrical_engineering": "stem",
    "elementary_mathematics": "stem",
    "formal_logic": "humanities",
    "global_facts": "other",
    "high_school_biology": "stem",
    "high_school_chemistry": "stem",
    "high_school_computer_science": "stem",
    "high_school_european_history": "humanities",
    "high_school_geography": "social_sciences",
    "high_school_government_and_politics": "social_sciences",
    "high_school_macroeconomics": "social_sciences",
    "high_school_mathematics": "stem",
    "high_school_microeconomics": "social_sciences",
    "high_school_physics": "stem",
    "high_school_psychology": "social_sciences",
    "high_school_statistics": "stem",
    "high_school_us_history": "humanities",
    "high_school_world_history": "humanities",
    "human_aging": "other",
    "human_sexuality": "social_sciences",
    "international_law": "humanities",
    "jurisprudence": "humanities",
    "logical_fallacies": "humanities",
    "machine_learning": "stem",
    "management": "other",
    "marketing": "other",
    "medical_genetics": "other",
    "miscellaneous": "other",
    "moral_disputes": "humanities",
    "moral_scenarios": "humanities",
    "nutrition": "other",
    "philosophy": "humanities",
    "prehistory": "humanities",
    "professional_accounting": "other",
    "professional_law": "humanities",
    "professional_medicine": "other",
    "professional_psychology": "social_sciences",
    "public_relations": "social_sciences",
    "security_studies": "social_sciences",
    "sociology": "social_sciences",
    "us_foreign_policy": "social_sciences",
    "virology": "other",
    "world_religions": "humanities",
}

BASE_YAML_NAME = "_default_template_yaml"
PREFIX = "mmlu_local"

COLUMN_NAMES = ["question", "choice_a", "choice_b", "choice_c", "choice_d", "answer"]


def subject_to_description(subject):
    return f"The following are multiple choice questions (with answers) about {' '.join(subject.split('_'))}.\n\n"


def main():
    categories_seen = set()

    for subject, category in SUBJECTS.items():
        categories_seen.add(category)
        tag = f"{PREFIX}_{category}_tasks"
        task_name = f"{PREFIX}_{subject}"

        description = subject_to_description(subject)
        task_alias = subject.replace("_", " ")

        yaml_dict = {
            "include": BASE_YAML_NAME,
            "tag": tag,
            "task": task_name,
            "task_alias": task_alias,
            "dataset_kwargs": {
                "column_names": COLUMN_NAMES,
                "data_files": {
                    "test": os.path.join(DATA_DIR, "test", f"{subject}_test.csv"),
                    "dev": os.path.join(DATA_DIR, "dev", f"{subject}_dev.csv"),
                },
            },
            "description": description,
        }

        file_path = os.path.join(TASKS_DIR, f"{PREFIX}_{subject}.yaml")
        with open(file_path, "w") as f:
            yaml.dump(yaml_dict, f, allow_unicode=True, default_style='"')
        print(f"Created: {file_path}")

    for category in ["stem", "humanities", "social_sciences", "other"]:
        if category not in categories_seen:
            continue

        group_name = f"{PREFIX}_{category}"
        group_alias = category.replace("_", " ")
        tag = f"{PREFIX}_{category}_tasks"

        group_yaml = {
            "group": group_name,
            "group_alias": group_alias,
            "task": [tag],
            "aggregate_metric_list": [
                {"metric": "acc", "weight_by_size": True}
            ],
            "metadata": {"version": 2},
        }

        file_path = os.path.join(TASKS_DIR, f"_{group_name.split('_', 1)[1]}.yaml")
        with open(file_path, "w") as f:
            yaml.dump(group_yaml, f, indent=4, default_flow_style=False)
        print(f"Created: {file_path}")

    root_yaml = {
        "group": PREFIX,
        "task": [
            f"{PREFIX}_stem",
            f"{PREFIX}_humanities",
            f"{PREFIX}_social_sciences",
            f"{PREFIX}_other",
        ],
        "aggregate_metric_list": [
            {"metric": "acc", "weight_by_size": True}
        ],
        "metadata": {"version": 2},
    }

    root_path = os.path.join(TASKS_DIR, f"_{PREFIX}.yaml")
    with open(root_path, "w") as f:
        yaml.dump(root_yaml, f, indent=4, default_flow_style=False)
    print(f"Created: {root_path}")


if __name__ == "__main__":
    main()

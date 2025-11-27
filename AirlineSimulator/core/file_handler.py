# core/file_handler.py
import csv
import os
from typing import List, Dict


class FileHandler:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # core folder
    DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), "data")
    LOG_PATH = os.path.join(os.path.dirname(BASE_DIR), "logs.txt")

    @staticmethod
    def ensure_data_dir():
        if not os.path.exists(FileHandler.DATA_DIR):
            os.makedirs(FileHandler.DATA_DIR)

    @staticmethod
    def load_csv(name: str) -> List[Dict[str, str]]:
        FileHandler.ensure_data_dir()
        path = os.path.join(FileHandler.DATA_DIR, name)
        if not os.path.exists(path):
            return []
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            return [row for row in reader]

    @staticmethod
    def save_csv(name: str, rows: List[Dict[str, str]], fieldnames: List[str]):
        FileHandler.ensure_data_dir()
        path = os.path.join(FileHandler.DATA_DIR, name)
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

    @staticmethod
    def log_operation(msg: str):
        with open(FileHandler.LOG_PATH, "a", encoding="utf-8") as f:
            f.write(f"{msg}\n")

    @staticmethod
    def export_schedule_csv(path: str, rows: List[Dict[str, str]], fieldnames: List[str]):
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

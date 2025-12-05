import csv
import logging
import os

class FileNotFound(Exception):
    pass


class FileCorrupted(Exception):
    pass

def logged(exc, mode="console"):
    def decorator(func):
        def wrapper(*args, **kwargs):
            logger = logging.getLogger(func.__name__)
            logger.setLevel(logging.ERROR)

            handler = None

            if mode == "console":
                handler = logging.StreamHandler()
            elif mode == "file":
                handler = logging.FileHandler("log.txt", encoding="utf-8")
            else:
                raise ValueError("Невідомий режим логування")

            formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
            handler.setFormatter(formatter)

            if not logger.handlers:
                logger.addHandler(handler)

            try:
                return func(*args, **kwargs)
            except exc as e:
                logger.error(f"{exc.__name__}: {e}")
                raise
            finally:
                logger.removeHandler(handler)

        return wrapper

    return decorator

class CSVFile:
    def __init__(self, path):
        self.path = path

        if not os.path.isfile(path):
            with open(path, "w", encoding="utf-8", newline="") as f:
                pass


    @logged(FileCorrupted, mode="console")
    def read(self):
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                return list(reader)
        except Exception:
            raise FileCorrupted("Помилка читання файлу")

    @logged(FileCorrupted, mode="file")
    def write(self, rows):
        try:
            with open(self.path, "w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f)
                writer.writerows(rows)
        except Exception:
            raise FileCorrupted("Не вдалося записати у файл")

    @logged(FileCorrupted, mode="file")
    def append(self, rows):
        try:
            with open(self.path, "a", encoding="utf-8", newline="") as f:
                writer = csv.writer(f)
                writer.writerows(rows)
        except Exception:
            raise FileCorrupted("Не вдалося дописати у файл")


def main():
    try:
        file = CSVFile("data.csv")
        print(file.read())
        file.write([["Name", "Age"], ["Andrii", 18]])
        print(file.read())
        file.append([["Yulia", 17]])
        print(file.read())
    except FileNotFound as e:
        print(e)
    except FileCorrupted as e:
        print(e)


if __name__ == "__main__":
    main()

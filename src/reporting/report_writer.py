import json
import os

import pandas as pd


class ReportWriter:
    def __init__(self, output_dir):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def _path(self, file_name):
        return os.path.join(self.output_dir, file_name)

    def write_json(self, file_name, payload):
        with open(self._path(file_name), "w", encoding="utf-8") as file:
            json.dump(payload, file, indent=2)

    def write_dataframe(self, file_name, dataframe):
        dataframe.to_csv(self._path(file_name), index=False)

    def write_rows(self, file_name, rows):
        pd.DataFrame(rows).to_csv(self._path(file_name), index=False)

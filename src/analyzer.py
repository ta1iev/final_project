import pandas as pd
from pathlib import Path
import logging

class OrderAnalyzer:
    def __init__(self, dir_path:str):
        base_dir = Path(__file__).resolve().parent.parent
        self._dir_path = base_dir / dir_path
        self._data = None
        self._metrics = None
        self._reports = None
        self.logs_dir = base_dir / 'logs'
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.INFO)

        if not self.logger.handlers:
            file_handler = logging.FileHandler(self.logs_dir / 'errors.log', encoding='utf-8')
            formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)

    def load_data(self, dataset_name: str, amount_column: str):
        pattern = f"{dataset_name}.csv"
        csv_files = list(self._dir_path.glob(pattern))
        if not csv_files:
            self.logger.warning(f'Файл {pattern} не найден')
            return None
        valid_df = []
        broken_df = []
        for f in csv_files:
            try:
                df= pd.read_csv(f)
                expected_cols = ["order_id","person_id","order_date","status","total_amount","currency","payment_method","shipping_method","notes"]
                missing_cols = [col for col in expected_cols if col not in df.columns]
                if missing_cols:
                    raise ValueError(f"Отсутствуют колонки: {missing_cols}")
                df[amount_column] = pd.to_numeric(df['total_amount'])
                df['source_file'] = f.name
                valid_df.append(df)
            except Exception as e:
                self.logger.error(f'Пропуск файла {f.name} : {e}')
                broken_df.append(f.name)
        self._data = pd.concat(valid_df, ignore_index=True)
        print(f'Обработанно файлов: {len(csv_files)}')
        print(f'Файлов с ошибками: {len(broken_df)}')
        return self._data
    def filtration(self, target_status: str):
        if self._data is None:
            self.logger.error('Данные еще не загруженны')
            return None
        self._data = self._data[self._data['status'] == target_status]
        return self._data
    def calculate_metrics(self, amount_column: str ):
        total_revenue = self._data[amount_column].sum()
        avg_rec = self._data[amount_column].mean()
        orders_amount = len(self._data)
        self._metrics = [total_revenue, avg_rec, orders_amount]
        return None 
    def save_reports(self, output_dir, output_filename):
        if not self._metrics:
            self.logger.error('Метрики не рассчитаны. Сохранять нечего')
            return 
        base_dir = Path(__file__).resolve().parent.parent
        reports_dir = base_dir / output_dir
        file_path = reports_dir / output_filename
        try:
            with open (file_path, 'w', encoding = 'utf-8') as f:
                f.write(f'Общая выручка: {self._metrics[0]} \n')
                f.write(f'Средний чек: {self._metrics[1]}  \n')
                f.write(f'Количество заказов: {self._metrics[2]}  \n')
        except Exception as e:
            self.logger.error(f'Ошибка при сохранении отчета: {e}')
        return
    



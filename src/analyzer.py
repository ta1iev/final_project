import pandas as pd
from pathlib import Path
import logging

class OrderAnalyzer:
    def __init__(self, log_dir: Path):
        self.logs_dir = log_dir
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.INFO)

        if not self.logger.handlers:
            file_handler = logging.FileHandler(self.logs_dir / 'errors.log', encoding='utf-8')
            formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)

    def load_data(self, dir_path: Path, dataset_name: str, amount_column: str, expected_cols: list) -> pd.DataFrame:
        pattern = f"{dataset_name}.csv"
        csv_files = list(dir_path.glob(pattern))
        
        if not csv_files:
            self.logger.warning(f'Файл {pattern} не найден в {dir_path}')
            return None
            
        valid_df = []
        broken_df = []
        
        for f in csv_files:
            try:
                df = pd.read_csv(f)
                missing_cols = [col for col in expected_cols if col not in df.columns]
                
                if missing_cols:
                    raise ValueError(f"Отсутствуют колонки: {missing_cols}")
                
                df[amount_column] = pd.to_numeric(df[amount_column])
                df['source_file'] = f.name
                valid_df.append(df)
                
            except Exception as e:
                self.logger.error(f'Пропуск файла {f.name} : {e}')
                broken_df.append(f.name)
                
        if not valid_df:
            self.logger.error('Нет валидных данных для объединения')
            return None

        data = pd.concat(valid_df, ignore_index=True)
        print(f'Обработанно файлов: {len(valid_df)}')
        print(f'Файлов с ошибками: {len(broken_df)}')
        
        return data

    def filtration(self, data: pd.DataFrame, status_column: str, target_status: str) -> pd.DataFrame:
        if data is None or data.empty:
            self.logger.error('Данные пусты')
            return data
            
        return data[data[status_column] == target_status]

    def calculate_metrics(self, data: pd.DataFrame, amount_column: str) -> dict:
        if data is None or data.empty:
            self.logger.warning('Нет данных для расчета метрик')
            return None

        total_revenue = data[amount_column].sum()
        avg_rec = data[amount_column].mean()
        orders_amount = len(data)

        return {
            'total_revenue': total_revenue,
            'avg_rec': avg_rec,
            'orders_amount': orders_amount
        }
        
    def save_reports(self, metrics: dict, output_dir: Path, output_filename: str):
        if not metrics:
            self.logger.error('Метрики не рассчитаны. Сохранять нечего')
            return 
            
        output_dir.mkdir(parents=True, exist_ok=True)
        file_path = output_dir / output_filename
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(f"Общая выручка: {metrics['total_revenue']} \n")
                f.write(f"Средний чек: {metrics['avg_rec']}  \n")
                f.write(f"Количество заказов: {metrics['orders_amount']}  \n")
        except Exception as e:
            self.logger.error(f'Ошибка при сохранении отчета: {e}')
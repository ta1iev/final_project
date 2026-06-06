from src.analyzer import OrderAnalyzer
import config

def main():
    analyzer = OrderAnalyzer(log_dir=config.log_dir)

    if config.data_source == 'csv':
        data = analyzer.load_data(
            dir_path=config.dir_path, 
            dataset_name=config.dataset_name, 
            amount_column=config.amount_column,
            expected_cols=config.expected_columns
        )
    else:
        raise ValueError(f"Неизвестный источник данных: {config.data_source}")
    
    if data is None or data.empty:
        print("Данные не загружены. Выполнение остановлено.")
        return

    filtered_data = analyzer.filtration(
        data=data, 
        status_column=config.status_column, 
        target_status=config.target_status
    )
    
    metrics = analyzer.calculate_metrics(
        data=filtered_data, 
        amount_column=config.amount_column
    )
    
    analyzer.save_reports(
        metrics=metrics, 
        output_dir=config.output_dir, 
        output_filename=config.output_filename
    )

    print(f'Отчет сохранен в {config.output_dir}')

if __name__ == "__main__":
    main()
from src.analyzer import OrderAnalyzer
import config

def main():
    analyzer = OrderAnalyzer(config.dir_path)

    if config.data_source == 'csv':
        analyzer.load_data(config.dataset_name, config.amount_column)
    else:
        raise ValueError(f"Неизвестный источник данных: {config.DATA_SOURCE}")
    
    analyzer.filtration(config.target_status)
    analyzer.calculate_metrics(config.amount_column)
    analyzer.save_reports(config.output_dir, config.output_filename)

    print(f'Отчет сохранен в {config.output_dir}')

if __name__ == "__main__":
    main()
    
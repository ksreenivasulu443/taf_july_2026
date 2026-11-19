from src.data_validations.count_validation import count_check


def test_count(read_data, read_config):
    source_df, target_df = read_data
    config = read_config
    status = count_check(source=source_df, target=target_df)
    assert status == 'PASS'

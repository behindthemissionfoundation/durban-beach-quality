import datetime as dt

import numpy as np
import pandas as pd
import pytest

from sts import collect, features, samples, score


def test_below_detection_is_kept_and_flagged():
    assert samples.parse_value('<10') == (10.0, True)
    assert samples.parse_value('< 10') == (10.0, True)
    assert samples.parse_value('24196') == (24196.0, False)


@pytest.mark.parametrize('raw, published, expected', [
    ('12/07/2026', dt.date(2026, 12, 10), dt.date(2026, 12, 7)),    # the known trap: month first
    ('08/10/2026', dt.date(2026, 10, 9), dt.date(2026, 10, 8)),     # day first
    ('06/23/2026', dt.date(2026, 6, 26), dt.date(2026, 6, 23)),     # can only be month first
])
def test_publication_date_settles_day_and_month(raw, published, expected):
    assert samples.resolve_pdf_date(raw, published)[0] == expected


def test_future_dates_are_refused():
    assert samples.resolve_pdf_date('20/12/2026', dt.date(2026, 12, 10))[0] is None


def test_pdf_rows_in_two_columns_and_wrapped_names():
    text = ('08/10/2026 THEKWINI BEACH 5794 OPEN 05/10/2026 BRIGHTON <10 CLOSED\n'
            'UMHLANGA\n06/10/2026 74 OPEN\nMAIN')
    rows = samples.from_pdf(text, dt.date(2026, 10, 9), 'x')
    assert [(r['beach'], r['value_raw'], r['status']) for r in rows] == [
        ('Thekwini', '5794', 'OPEN'), ('Brighton', '<10', 'CLOSED'), ('Umhlanga Rocks Main', '74', 'OPEN')]


def frame(rows):
    df = pd.DataFrame(rows, columns=['sample_date', 'beach', 'value'])
    df['sample_date'] = pd.to_datetime(df.sample_date)
    df['unsafe'] = df.value >= 500
    return df


def test_history_never_uses_results_that_were_not_yet_public():
    s = frame([('2024-01-01', 'A', 900), ('2024-01-05', 'A', 10), ('2024-01-10', 'A', 700)])
    h = features.add_history(s, lag_days=7)
    assert np.isnan(h.last_value[0]) and np.isnan(h.last_value[1])
    assert h.last_value[2] == 900      # 5 January is only 5 days old on the 10th


def test_changing_the_tested_and_later_samples_does_not_change_history():
    rows = [('2024-01-01', 'A', 900), ('2024-02-01', 'A', 10), ('2024-03-01', 'A', 10)]
    a = features.add_history(frame(rows), lag_days=7)
    rows[1:] = [('2024-02-01', 'A', 9999), ('2024-03-01', 'A', 9999)]
    b = features.add_history(frame(rows), lag_days=7)
    assert a.last_value[1] == b.last_value[1] and a.beach_rate[1] == b.beach_rate[1]


def test_missing_rain_gives_missing_not_zero():
    when = pd.Timestamp('2024-01-02 07:00', tz='UTC')
    wx = pd.DataFrame({'rain': 1.0}, index=pd.date_range(when - pd.Timedelta(hours=47), when, freq='h'))
    assert features.rain_before(wx, when, 24) == 24
    assert np.isnan(features.rain_before(wx, when, 72))
    wx.iloc[-3, 0] = np.nan
    assert np.isnan(features.rain_before(wx, when, 24))


def test_rates():
    r = score.rates([1, 1, 0, 0, 0], [1, 0, 1, 0, 0])
    assert (r['missed'], r['false_alarms'], r['missed_rate']) == (1, 1, .5)
    assert r['false_alarm_rate'] == pytest.approx(1 / 3)
    assert r['cost'] == pytest.approx((score.MISS_COST + 1) / 5 * 100)


def test_collector_finds_sheets_and_names_them_by_publication_date():
    html = '<a href="https://www.durban.gov.za/uploads/0000/12/2026/12/10/beachresults10dec2026.pdf">x</a>'
    (name, url), = collect.sheets(html).items()
    assert samples.published_from_name(name) == dt.date(2026, 12, 10) and url.endswith('dec2026.pdf')


def test_secondary_readings_keep_labs_apart_and_leave_out_untrusted_rows(tmp_path):
    head = 'sample_date,date_raw,published_date,beach,indicator,value_raw,sampler,source_type,source_url,note'
    f = tmp_path / 'r.csv'
    f.write_text('\n'.join([head, '2023-11-16,x,2023-11-20,Point Beach,E. coli,1296,Talbot,page,u,',
                            '2023-11-16,x,2023-11-20,Point Beach,E. coli,"2,613",eThekwini Municipality,page,u,',
                            '2023-11-16,x,2023-11-20,Point Beach,E. coli,5,eThekwini Municipality,snippet,u,',
                            ',x,2023-11-20,Point Beach,E. coli,5,Talbot,page,u,',
                            '2023-11-16,x,2023-11-20,Salt Rock Beach,E. coli,5,Talbot,page,u,OUTSIDE eThekwini']))
    assert [(r['beach'], r['lab'], r['value_raw']) for r in samples.from_secondary(f)] == [
        ('Point', 'talbot', '1296'), ('Point', 'city', '2613')]


def test_every_secondary_name_is_a_known_beach():
    assert set(samples.SECONDARY_NAMES.values()) <= set(pd.read_csv(samples.BEACHES).beach)

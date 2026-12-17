"""Write the two spreadsheets in share/ for people outside the project. Run: python -m sts.share (after sts.samples)"""
import pandas as pd

from sts import ROOT

OUT = ROOT / 'share'


def main():
    s = pd.read_csv(ROOT / 'data/samples.csv', parse_dates=['sample_date'])
    s = s.merge(pd.read_csv(ROOT / 'data/beaches.csv')[['beach', 'lat', 'lon']], on='beach', how='left')
    s = s.sort_values(['beach', 'indicator', 'sample_date', 'lab'])
    s.rename(columns=dict(lab='tested_by', value_raw='result_as_published', value='result_number',
                          published='seen_published_by', status='beach_status_on_sheet',
                          all_values='all_published_values'))[
        ['beach', 'sample_date', 'tested_by', 'indicator', 'result_as_published', 'result_number', 'seen_published_by',
         'beach_status_on_sheet', 'source', 'all_published_values', 'lat', 'lon']].to_csv(
        OUT / 'durban_beach_samples.csv', index=False)
    e = s[s.indicator == 'ecoli'].assign(unsafe=lambda d: d.value >= 500)
    g = e.groupby('beach')
    out = pd.DataFrame(dict(samples=g.size(), unsafe_500_or_more=g.unsafe.sum(), percent_unsafe=(100 * g.unsafe.mean()).round(),
                            city_samples=g.lab.agg(lambda v: (v == 'city').sum()),
                            talbot_samples=g.lab.agg(lambda v: (v == 'talbot').sum()),
                            first_sample=g.sample_date.min().dt.date, latest_sample=g.sample_date.max().dt.date,
                            latest_result=g.value_raw.last(), highest_result=g.value.max()))
    out.sort_values('percent_unsafe', ascending=False).to_csv(OUT / 'durban_beach_summary.csv')
    print(out.sort_values('percent_unsafe', ascending=False).head(12).to_string())
    print(len(e), 'E. coli results,', int(e.unsafe.sum()), 'unsafe')


if __name__ == '__main__':
    main()

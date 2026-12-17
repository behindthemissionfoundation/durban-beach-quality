import csv
R=[]
H="sample_date,date_raw,published_date,beach,indicator,value_raw,sampler,source_type,source_url,note".split(',')
def add(sd,raw,pub,rows,sampler,st,url,note='',ind='E. coli'):
    for b,v in rows: R.append([sd,raw,pub,b,ind,str(v),sampler,st,url,note])
def P(s): return [tuple(x.strip() for x in r.split('=')) for r in s.split(';')]
M='eThekwini Municipality'; T='Talbot'; I='DUT IWWT'
DM='https://www.dailymaverick.co.za/article/'
# municipal PDF live
u='https://www.durban.gov.za/uploads//0000/12/2026/12/07/beachwaterqualityresults07dec26.pdf'
n='PDF prints MM/DD/YYYY on this row; status OPEN unless noted'
add('2026-11-30','11/30/2026','2026-12-07',P('Wedge=313;Point=10;uShaka=10;Addington=75;North Beach=86;Bay of Plenty=86;Battery Beach=160;Country Club=161;Thekwini Beach=85;Laguna Beach=10;Westbrook=<10;Umdloti Main=75;Umhlanga Main=187;Bronze Beach=120;Toti Main=201;Brighton=10;Umgababa=20;Doonside Beach=41;Winklespruit=216;Pipeline=85'),M,'page',u,n)
add('2026-11-30','11/30/2026','2026-12-07',P('Ansteys=743;Reunion=820'),M,'page',u,'PDF prints MM/DD/YYYY on this row; status CLOSED')
add('2026-12-01','12/01/2026','2026-12-07',[('South Beach',187)],M,'page',u,'Read as MM/DD (other rows 11/30/2026), i.e. 1 Dec; status OPEN')
add('2026-11-24','24/11/2026','2026-12-07',[('Karridene Beach',148)],M,'page',u,'This row prints DD/MM/YYYY; status OPEN')
# municipal Nov 2023 sheet (image in DM)
u=DM+'2023-11-26-durban-tries-to-hide-crappy-sea-water-quality-results-again/'
n='Municipal results sheet reproduced as image in article; status OPEN'
add('2023-11-20','20/11/2023','2023-11-26',P('Wedge=85;Point=20;uShaka=52;Addington=20;South Beach=197;North Beach=173;Bay of Plenty=465;Thekwini Beach=325;Laguna Beach=327'),M,'page',u,n)
add('2023-11-20','20/11//2023','2023-11-26',[('Battery Beach',146)],M,'page',u,n+'; date typo as printed')
add('2023-11-20','20/11/023','2023-11-26',[('Country Club',350)],M,'page',u,n+'; year typo as printed')
add('2023-11-13','13/11/2023','2023-11-26',P('Westbrook=20;Umdloti Main=10;Umhlanga Main=97;Bronze Beach=309'),M,'page',u,n)
add('2023-11-17','17/11/2023','2023-11-26',P('Toti Main=31;Pipeline=173'),M,'page',u,n)
add('2023-11-15','15/11/2023','2023-11-26',P('Ansteys=10;Brighton=450;Reunion=195'),M,'page',u,n)
add('2023-11-16','16/11/2023','2023-11-26',P('Umgababa=209;Warner Beach=420;Winklespruit=256'),M,'page',u,n)
add('2023-11-13','13 November','2023-11-26',[('Umhlanga Lighthouse',20)],M,'page',u,'Article text')
n='Joint-sampling table image in article'
add('2023-11-16','16-11-23','2023-11-26',P('Point Beach=1296;uShaka Beach=1726;South Beach=1723;North Beach=3076;Battery Beach=4884;Country Club Beach=12033'),T,'page',u,n)
add('2023-11-16','16-11-23','2023-11-26',P('Point Beach=2613;uShaka Beach=2247;South Beach=7270;North Beach=1968;Battery Beach=7701;Country Club Beach=15290'),M,'page',u,n+' (eThekwini column)')
# 2022
u=DM+'2022-08-22-durbans-sewage-fouled-beaches-closed-again-after-dead-fish-wash-up-in-umgeni-river/'
n='Talbot/Adopt-a-River results image in article'
add('2022-08-18','18-08-22','2022-08-22',P('Point Beach=1860;uShaka Beach=1210;South Beach=1576;North Beach=816;Battery Beach=9208;Country Club Beach=3654;Marine Surf Beach=1439;Umhlanga Main Beach=24196;Bronze Beach=17329'),T,'page',u,n)
add('2022-08-18','18-08-22','2022-08-22',P('Umgeni River - Northern Works=461100;Umgeni River - Riverside=23820000;Umgeni River - Kingfisher Canoe Club=866400'),T,'page',u,n+'; RIVER site, not beach')
u=DM+'2022-09-04-big-stink-as-ethekwini-hides-its-durban-beach-water-lab-results/'
add('2022-08-25','25-08-22','2022-09-04',P('Point Beach=740;uShaka Beach=850;South Beach=1090;North Beach=1000;Battery Beach=2130;Country Club Beach=2410;Marine Surf Beach=21100'),T,'page',u,n)
add('2022-08-30','30082022','2022-09-04',[('Battery Beach',110)],M,'page',u,'Beach noticeboard photo')
add('2022-08-30','30082022','2022-09-04',[('Battery Beach',649)],M,'page',u,'Beach noticeboard photo','Enterococcus')
add('2022-09-01','01092022','2022-09-04',[('Battery Beach',1043)],M,'page',u,'Beach noticeboard photo')
add('2022-09-01','01092022','2022-09-04',[('Battery Beach',649)],M,'page',u,'Beach noticeboard photo; same value as 30 Aug board, possibly not updated','Enterococcus')
add('','signboards early last week','2022-09-04',P('Bay of Plenty=52;uShaka=86;Addington/Marine Surf=106;Point=120;North Beach=148;Country Club=393;Wedge=3,873;Thekwini Beach=24,196'),M,'page',u,'Noticeboard values quoted in text; sampling date not stated')
u=DM+'2022-12-01-surf-city-mayor-leaps-into-sea-to-prove-durbans-beaches-are-hunky-dory-again/'
n='Joint Talbot/eThekwini table image in article'
add('2022-11-24','24-11-22','2022-12-01',P('Point Beach=404;uShaka Beach=364;South Beach=437;North Beach=1291;Battery Beach=3441;Country Club Beach=9208;Westbrook Main Beach=1664;Westbrook Point Beach (2km N of Main)=<10'),T,'page',u,n)
add('2022-11-24','24-11-22','2022-12-01',P('Point Beach=408;uShaka Beach=292;South Beach=706;North Beach=2014;Battery Beach=4198;Country Club Beach=64880'),M,'page',u,n+' (eThekwini column)')
add('2022-11-25','25-11-22','2022-12-01',P('Umhlanga Main Beach=41;Umhlanga Bronze Beach=<10'),T,'page',u,n)
add('2022-11-25','25-11-22','2022-12-01',P('Umhlanga Main Beach=10;Umhlanga Bronze Beach=10'),M,'page',u,n+' (eThekwini column)')
add('2022-11-24','24-11-22','2022-12-01',P('Umgeni River - Northern Works=1935000;Umgeni River - Kingfisher Canoe Club=132000;Umgeni River - Riverside=14136000'),T,'page',u,n+'; RIVER site, not beach')
add('2022-11-24','24-11-22','2022-12-01',P('Umgeni River - Northern Works=> 241960;Umgeni River - Kingfisher Canoe Club=198630;Umgeni River - Riverside=> 241960'),M,'page',u,n+' (eThekwini column); RIVER site, not beach')
u=DM+'2022-01-09-ethekwini-accused-of-deliberately-misleading-the-public-over-sewage-polluted-beaches/'
add('2022-01-06','6 January','2022-01-09',P('North Beach=4,569;Bay of Plenty=12,997'),'not stated','page',u,'Article text: results obtained by Our Burning Planet')
add('2022-01-06','6 January','2022-01-09',[('Suncoast and Laguna beaches','9,208')],'not stated','page',u,'Article gives one value for Suncoast and Laguna together')
u='https://www.news24.com/southafrica/news/durban-visitors-splash-more-than-r15bn-in-festive-spending-says-mayor-as-he-confirms-14-beaches-safe-20230112'
add('','on the very day [of the mayor\'s swim]','2023-01-12',P('Umhlanga Beach=1 616;North Beach=556'),T,'page',u,'Sampling date not given as a calendar date')
# IWWT
u='https://www.citizen.co.za/berea-mail/news-headlines/local-news/2023/09/27/e-coli-levels-at-durban-beaches-tested/'
add('2023-09-21','September 21','2023-09-27',P('Glenashley Beach=288;Laguna Beach=8 664;Umhlanga Beach=537;Bay of Plenty Beach=644;Virginia Beach=14 136;Addington Beach=551'),I,'page',u,'')
u='https://www.dut.ac.za/water-quality-tests-at-durban-beaches-3rd-july-2024/'
n='Map image; number matched to legend number'
add('2024-07-03','3rd July 2024','2024-07',P('Ballito Tidal Pool=2723;Westbrook Beach=368;Umdloti Beach=>24196;Bronze Beach=122;Umhlanga Lighthouse=<10;Glenashley Beach=1658;Virginia Beach=1287;Umgeni River mouth=3448;Laguna Beach=1106;Country Club Beach=1274;Bay of Plenty=512;Addington Beach=4352;uShaka Beach=311'),I,'page',u,n)
add('2024-07-03','3rd July 2024','2024-07',[('Umgeni River','>24196')],I,'page',u,n+'; RIVER site, not beach')
u='https://www.dut.ac.za/water-quality-testing-reveals-durban-beach-conditions/'
n='Map image (MPN/100ml); number matched to legend number'
add('2025-04-17','17 April 2025','2025-04',P('Westbrook Beach=4884;Bronze Beach=3255;Umhlanga Lighthouse=31;Virginia Beach=4611;Blue Lagoon Beach=7701;North Beach=401;Golden Mile Beach=435;Addington Beach=510;uShaka Beach=243'),I,'page',u,n)
add('2025-04-17','17 April 2025','2025-04',[('Umgeni River','>24196')],I,'page',u,n+'; RIVER site, not beach')
u='https://www.citizen.co.za/berea-mail/news-headlines/2026/11/30/mngeni-river-e-coli-levels-remain-high-some-beaches-closed/'
n='Map image; date from article text'
add('2026-11-24','November 24','2026-11-30',P('Westbrook Beach=51;Bronze Beach=20;Umhlanga Rocks Lighthouse=197;Virginia Beach=633;North Beach=20;Golden Mile Durban=950;Addington Beach=529;uShaka Beach=20'),I,'page',u,n)
add('2026-11-24','November 24','2026-11-30',[('Umgeni River Bird Park','>24196')],I,'page',u,n+'; RIVER site, not beach')
u='https://whatsondurban.co.za/surf-report/'
for d,raw,v in [('2026-12-15','15 Dec','504 10 31 414 51 85 104 20 >24,196'),('2026-12-08','8 Dec','10 <1.0 20 384 20 30 295 20 >24,196'),('2026-12-01','1 Dec','51 10 52 420 168 41 41 10 19,863')]:
    for b,x in zip(['Westbrook Beach','Bronze Beach','Umhlanga Rocks Lighthouse','Virginia Beach','North Beach','Golden Mile Durban','Addington Beach','uShaka Beach','Umgeni River Bird Park'],v.split()):
        add(d,raw,'2026-12-16',[(b,x)],I,'page',u,'Aggregator table transcribed from IWWT map'+('; RIVER site, not beach' if 'River' in b else ''))
bs="Sheffield Beach;Tiffany's Beach;Salt Rock Beach;Shaka's Rock Beach;Thompson Bay;Willard Beach;Clarke Bay;Salmon Bay;Salt Rock Tidal Pool;Shaka's Rock Tidal Pool;Thompson Bay Tidal Pool;Hawkin's Tidal Pool".split(';')
late={'Willard Beach','Clarke Bay','Salmon Bay',"Hawkin's Tidal Pool"}
for a,b_,v in [(('2026-12-08','8 Dec 2026'),)*2+('2 0 2 0 0 0 1 0 0 2 2 6',),(('2026-11-24','24 Nov 2026'),('2026-12-01','1 Dec 2026'),'10 24 0 2 46 2 14 12 32 4 2 2'),(('2026-11-10','10 Nov'),('2026-11-17','17 Nov'),'0 6 8 6 22 18 14 4 4 4 4 124'),(('2026-10-27','27 October 2026'),)*2+('0 0 2 0 72 2 14 2 108 28 2 28',),(('2026-10-13','13 October 2026'),)*2+('0 0 0 0 6 8 0 2 0 2 4 2',)]:
    for b,x in zip(bs,v.split()):
        d=b_ if b in late else a
        add(d[0],d[1],'2026-12-16',[(b,x)],'North Coast programme (publisher unverified by site; Ballito UIP referenced)','page',u,'OUTSIDE eThekwini (KwaDukuza/Ballito); aggregator table')
# Citizen Dec 2025
u='https://www.citizen.co.za/news/these-are-the-15-durban-beaches-to-avoid-this-december-and-why/'
n='Article says tests between 12 and 26 November 2025; row date not stated'
add('2025-11-25','25 November','2025-12-01',[('Westbrook',909)],M,'page',u,'from city beachwater portal')
add('2025-11-25','25 November','2025-12-01',[('Westbrook','1 725')],M,'page',u,'from city beachwater portal','Enterococcus')
add('2025-11-13','13 November','2025-12-01',[('Umlaas','24 196')],M,'page',u,'')
add('2025-11-11','two days earlier [than 13 November]','2025-12-01',[('Umlaas',121)],M,'page',u,'Date computed from article wording','Enterococcus')
add('2025-11-26','26 November','2025-12-01',[('Umkomaas',573)],M,'page',u,'')
add('2025-11-26','26 November','2025-12-01',[('Umkomaas','1 081')],M,'page',u,'','Enterococcus')
for b,e,c in [('Casuarina (Tongaat)','2 187','1 430'),('La Mercy','24 196','24 196'),('Umhlanga Rocks Bronze','1 374','738'),('Umhlanga Rocks Main','2 178','691'),("Granny's Pool",'1 904','538'),('Umhlanga Lighthouse','3 784','763'),('Beachwood','4 611','1 860')]:
    add('','','2025-12-01',[(b,e)],M,'page',u,n); add('','','2025-12-01',[(b,c)],M,'page',u,n,'Enterococcus')
add('','','2025-12-01',[('Umdloti South','327')],M,'page',u,n,'Enterococcus')
u='https://www.newsday.co.za/south-africa/12569/'
add('','','2025-12-08',[('Bronze Beach',209)],M,'page',u,'Article: municipal social media post of 3 December; read via WebFetch summary')
u='https://thepost.co.za/mercury/news/2024-07-10-shocking-water-quality-at-durban-beaches/'
add('2024-07-01','July 1','2024-07-10',P('Westbrook Beach=865;Ansteys=880;Reunion=19 863'),M,'page',u,'Article: City report on its testing on July 1; all three closed')
# snippets
S='Deleted PDF (404). Value from WebSearch result summary, not raw text; '
u='https://durban.gov.za/uploads/0000/7/2025/11/06/beaches-pools.pdf'
add('2025-10-27','27/10/2025','2025-11-06',P('Westbrook=20;Umdloti Main=84;Bronze Beach=41'),M,'snippet',u,S+'OPEN')
add('2025-10-27','27/10/2025','2025-11-06',[('Umhlanga Main',63)],M,'snippet',u,S+'beach name split across lines, pairing less certain')
add('2025-10-28','28/10/2025','2025-11-06',P('Thekwini Beach=98;Laguna Beach=256'),M,'snippet',u,S+'OPEN')
add('','','2025-11-06',[('Reunion',8164)],M,'snippet',u,S+'CLOSED; row date between 28 and 31 Oct 2025')
u='https://www.durban.gov.za/uploads/0000/13/2025/12/11/beaches-pools.pdf'
q=S+'layout garbled, pairing of date/beach/value unconfirmed'
add('2025-12-09','09/12/2025','2025-12-11',P('Wedge=474;Point=52;Addington=134;South Beach=480;Umhlanga Main=10;Bronze Beach=10'),M,'snippet',u,q)
add('2025-12-10','10/12/2025','2025-12-11',P('Toti Main=20;Umgababa=20;Battery Beach=1259'),M,'snippet',u,q)
add('2025-12-10','10 Dec','2025-12-11',P('Brighton=10;Doonside=52;Winklespruit=121;Pipeline=31;Thekwini Beach=109;Laguna Beach=52;Country Club=75'),M,'snippet',u,q)
add('2025-12-08','08/12/2025','2025-12-11',P('Ansteys=10;Westbrook=10'),M,'snippet',u,q)
add('2025-12-08','8 Dec','2025-12-11',[('Umdloti Main',30)],M,'snippet',u,q)
add('2025-11-27','27 Nov','2025-12-11',[('Reunion',62)],M,'snippet',u,q)
u='https://www.durban.gov.za/uploads/0000/13/2026/02/27/beach-water-quality-results-27-february-2026-converted.pdf'
add('2026-02-25','25/02/2026','2026-02-27',P('Battery Beach=733;Country Club=199;Thekwini Beach=135;Laguna Beach=269;Point=228'),M,'snippet',u,S+'Battery CLOSED, rest OPEN')
add('2026-02-25','25 Feb','2026-02-27',P('uShaka=108;Addington=282;South Beach=204;North Beach=695;Bay of Plenty=388;Umhlanga Main=86'),M,'snippet',u,q)
add('2026-02-24','24 Feb','2026-02-27',P('Bronze Beach=331;Brighton=318;Reunion=443'),M,'snippet',u,q)
add('2026-02-09','9 Feb','2026-02-27',P('Westbrook=10;Umdloti Main=30;Ansteys=41'),M,'snippet',u,q)
add('2026-02-04','4 Feb','2026-02-27',P('Toti Main=75;Umgababa=10'),M,'snippet',u,q)
u='https://www.durban.gov.za/uploads/0000/13/2026/03/09/beach-water-quality-results-09-march-2026.pdf'
add('2026-03-02','2 March 2026','2026-03-09',P('Westbrook=241;Umdloti Main=443'),M,'snippet',u,q)
add('2026-03-03','03/03/2026','2026-03-09',P('Wedge=313;Thekwini Beach=216;Laguna Beach=241;Battery Beach=132'),M,'snippet',u,q)
add('2026-03-04','04/03/2026','2026-03-09',[('Country Club',189)],M,'snippet',u,q)
add('','','2026-03-09',P('Umhlanga Main=428;Bronze Beach=373;Toti Main=63;Ansteys=20;Brighton=41;Umgababa=10;Doonside Beach=417;uShaka=187;Addington=350;South Beach=185;North Beach=173;Bay of Plenty=122;Point=63'),M,'snippet',u,q+'; row date not shown, sheet spans 02/03 to 06/03/2026')
u='https://www.durban.gov.za/uploads/0000/17/2026/10/15/beachstatus.pdf'
add('2026-10-12','12/10/2026','2026-10-15',P('Wedge=203;Bay of Plenty=189;Battery Beach=303;Country Club=213;Thekwini Beach=487;Laguna Beach=377'),M,'snippet',u,S+'DD/MM (PDF uploaded 15 Oct); OPEN')
add('2026-10-13','13/10/2026','2026-10-15',P('Westbrook=110;Umdloti Main=<10;Umhlanga Main=10;Bronze Beach=20'),M,'snippet',u,S+'OPEN')
add('2026-10-05','5 October 2026','2026-10-15',P('Toti Main=<10;Ansteys=52'),M,'snippet',u,S+'raw printed date not seen, check day/month')
add('','','2026-10-15',[('Reunion',408)],M,'snippet',u,S+'row date not shown')
add('2026-10-19','19 October 2026','2026-10-22',[('Umdloti Main',30)],M,'snippet','https://visitumdloti.com/are-durban-beaches-safe-to-swim','Earlier version of page (snapshot 22 Oct 2026) per search summary')
u='https://visitumdloti.com/are-durban-beaches-safe-to-swim'
add('2026-12-08','8 December 2026','2026-12-10',P('Umdloti South=10;Umdloti Tidal Area=10;La Mercy=10'),M,'page',u,'Aggregator of city portal, snapshot 10 Dec 2026')
add('2026-11-30','30 November 2026','2026-12-10',P('Umdloti Main=75;Umhlanga Rocks Bronze=120'),M,'page',u,'Aggregator of city portal, snapshot 10 Dec 2026')
if __name__=='__main__':
    with open('readings.csv','w',newline='') as f: w=csv.writer(f); w.writerow(H); w.writerows(R)
    print(len(R))

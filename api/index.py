import requests as req
from flask_cors import CORS
from datetime import date, datetime
from icalendar import Calendar, Event
from flask import Flask, Response

app = Flask(__name__)
CORS(app)

def moon_info(d):
  if 1 <= d <= 2: return ['삭', '🌑']
  if 3 <= d <= 8: return ['초승달', '🌒']
  if 9 <= d <= 10: return ['상현달', '🌓']
  if 11 <= d <= 14: return ['상현망', '🌔']
  if 15 <= d <= 17: return ['보름달', '🌕']
  if 18 <= d <= 21: return ['하현망', '🌖']
  if 22 <= d <= 23: return ['하현달', '🌗']
  return ['그믐달', '🌘']

@app.route('/')
def home(): return '천문달력.ics'


@app.route('/cal')
def cal():
  year = date.today().year
  id = 1
  cal = Calendar()
  cal.add('prodid', '-//DM//KO')
  cal.add('version', '2.0')
  cal.add('x-wr-calname', f'천문 달력')
  cal.add('x-wr-timezone', 'Asia/Seoul')

  for m in range(1, 14):
    if m == 13: year += 1; m = 1
    url = 'https://astro.kasi.re.kr/life/pageView/7'
    data = {'yyyy': str(year), 'mm': str(m).zfill(2)}
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36'}
    res = req.post(url, data=data, headers=headers)

    t = res.text
    t = t[t.index('</tr>')+5:t.index('</tbody>')]
    day = 1

    while 1:
      if t.find('data') == -1: break
      t = t[t.index('<strong>')+3:]

      # 달 아이콘 파싱
      r = t[t.index('_moon')+5:]
      moon_i = int(r[:r.index('.png')])

      # 음력 파싱
      r = t[t.index('"data">')+7:]
      lunar_day = r[:r.index('<')].strip()

      # 월령 파싱
      r = t[t.index('"phase"')+8:]
      lunar_phase = r[:r.index('<')].strip()

      # 천문 이벤트 파싱
      events = [i.strip().replace('</li>', '') for i in t[t.index('<li>')+4:t.index('</ul>')].split('<li>')]

      info = [] # 일출, 일몰, 월출, 월몰 순
      for k in '일출 일몰 월출 월몰'.split():
        r = t[t.index(k+'</strong>')+11:]
        info.append(r[:r.index('<')])

      t = t[t.index('</td>') + 5:]

      moon = moon_info(moon_i)
      title = f'{moon[1]} {moon[0]}'
      msg = f'음 {lunar_day} \n{moon[1]} {moon[0]} - {lunar_phase} \n\n일출 {info[0]} 일몰 {info[1]} \n월출 {info[2]} 월몰 {info[3]}'
      if events[0] != '':
        msg += '\n\n[천문 일정]\n' + '\n'.join(events) + '\n\n'
        title += f' ({len(events)})'

      edate = datetime.strptime(f"{year}-{m}-{str(day).zfill(2)}", "%Y-%m-%d").date()

      evt = Event()
      evt.add('uid', f'ast-{id}')
      evt.add('summary', title)
      evt.add('dtstart', edate)
      evt.add('dtend', edate)
      evt.add('description', msg)
      evt.add('status', 'CONFIRMED')

      cal.add_component(evt)
      id += 1
      day += 1

  ics = cal.to_ical().decode('utf-8')
  return Response(ics, mimetype='text/calendar', headers={'Content-Disposition': 'attachment; filename="calendar.ics"'})

"""python3 source/tools/test_line_status.py : does the status check see a station or line that isn't running? (made-up pages and data)"""
import datetime, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import line_status as LS
bad = []


def eq(a, b, m):
    print(('ok   ' if a == b else 'FAIL ') + m + ('' if a == b else f': {a!r}, not {b!r}'))
    if a != b: bad.append(m)


Z = {'A': '甲村', 'B': '乙村', 'C': '丙村', 'D': '丁村', 'E': '戊村'}
D = lambda st='ABCDE', x='': dict(stations=[dict(id='CD:' + k, zh=z, lines=['CD30']) for k, z in Z.items()] + ([dict(id='R:' + x, zh=x, lines=['HSR'])] if x else []),
                                  lines=[dict(id='CD30', city='CD', kind='metro', name='Line 30', st=['CD:' + k for k in st])] + ([dict(id='HSR', city='CN', kind='rail', name='Fast line', st=['R:' + x])] if x else []))
T = '成都地铁30号线'
row = lambda z, style='', more='': f"\n|-{style}\n| [[{z}站|{z}]] || {more}"
page = lambda **kw: {T: [T, '{{Infobox rail line|status=' + kw.get('status', '营运中') + '\n}}\n{|' + ''.join(row(z, *kw.get(k, ('', ''))) for k, z in Z.items()) + '\n|}']}
S = lambda P, d=None: sorted(LS.look(d or D(), P)[1])

eq(S(page()), [], 'all running: no sign')
eq(LS.look(D(), page())[0], {'CD30': 'zh.wikipedia: ' + T}, 'and the page counts as proof for the line')
eq(S(page(B=(' style="color:grey"', ''))), ['CD:B@CD30'], 'a grey row')
eq(S(page(C=('', '暂缓开通'))), ['CD:C@CD30'], 'postponed')
eq(S(page(C=('', '暫緩啟用'))), ['CD:C@CD30'], 'postponed, in traditional characters')
eq(S(page(D=('', '预留车站'))), ['CD:D@CD30'], 'only reserved')
eq(S(page(E=('', '因施工停用'))), ['CD:E@CD30'], 'out of use')
eq(S(page(E=('', '<!-- 暂缓开通 -->'))), [], 'a hidden remark is not a sign')
R = lambda r: S({T: [T, page()[T][1].replace("| [[乙村站|乙村]] || ", r)]})
eq(R("|| 3\n| ''{{stl|成都地铁|乙村}}'' || 1.2"), ['CD:B@CD30'], 'its name in slanted letters: how the encyclopedia writes a station that is not open')
eq(R("|| 3\n| '''{{stl|成都地铁|乙村}}''' || 1.2"), [], 'in bold: nothing wrong')
eq(R("|| 3\n|style=\"background-color:#CCC\"| {{stl|成都地铁|乙村}} || 1.2"), ['CD:B@CD30'], 'its name in a grey cell')
eq(R("| {{stl|成都地铁|乙村}} || ''{{rcb|成都地铁|17}}''（建设中）"), [], 'only the line you could change to is not open')
eq(R("| {{stl|成都地铁|乙村}}\n| 侧式\n| 预留站"), ['CD:B@CD30'], 'reserved, in a cell of its own')
eq(R('| {{stl|成都地铁|甲村}}<ref name="a/b" />\n|-\n| ' + "''{{stl|成都地铁|乙村}}''<ref>x</ref> || "), ['CD:B@CD30'], 'a footnote used twice does not swallow the rows after it')
Q = lambda s: S({T: [T, page()[T][1] + '\n== 历史 ==\n' + s]})
eq(Q('2025年12月16日开通，其中玉村、丁村两站暂缓开通。'), ['CD:D@CD30'], 'said in the text')
eq(Q('剩余区间（[[丁村站|丁村]]至骡马市）则需等待至2027年开通。'), ['CD:D@CD30'], 'the rest of the line opens later')
eq(Q('丁村站因客流低迷，现时暂停服务。'), ['CD:D@CD30'], 'out of service')
eq(Q('2022年因疫情，丁村站暂停服务。'), [], 'closed for Covid: long ago')
eq(Q('丁村站的C出入口暂缓开通。'), [], 'only an exit')
eq(Q('丁村站：换乘14号线。14号线为远期规划线路，未作预留。'), [], 'a change to a line of the future')
eq(S({T: [T, page()[T][1].replace('戊村', '己村')]}), ['+CD:己村@CD30', 'CD:E@CD30'], 'a station that its line’s page does not name, and one there that the app lacks: a new name?')
plain = lambda *zs, head='': {T: [T, '{{Infobox rail line|status=营运中\n}}\n' + head + '\n{| class="wikitable"\n! 站名 !! 开通日期' + ''.join(f'\n|-\n! {z}\n| {on}' for z, on in zs) + '\n|}']}
old = [(z, '2020年5月1日') for z in Z.values()]
eq(S(plain(*old, ('己村', '2025年6月18日'))), ['+CD:己村@CD30'], 'a table with bare names, no links: a new station is seen there too')
eq(S(plain(*old, ("''己村''", '（预留）'))), [], 'also that it is only reserved')
eq(S({T: [T, '{{Infobox rail line|status=营运中\n}}\n设有甲村、乙村、丙村、丁村、戊村五站。']}), ['?CD30'], 'no table that can be read: say so, or new stations would go unnoticed')
eq(S(plain(*old[:2], head='丙村、丁村、戊村')), ['?CD30'], 'the same when it has only a few of our stations')
mix = lambda extra='': {T: [T, '{{Infobox rail line|status=营运中\n}}\n{|\n! 编号\n! 车站名称\n! 站台' + ''.join(f'\n|-\n|●\n|{{{{编号|{k}}}}}\n|{z}\n| rowspan="9" |地面' for k, z in enumerate(['[[甲村站|甲村]]', '乙村', '丙村', '[[丁村站 (成都)|丁村]]', '戊村'])) + extra + '\n|}']}
eq(S(mix()), [], 'a table with links on some names only')
eq(S(mix('\n|-\n|●\n|{{编号|6}}\n|己村\n|侧式')), ['+CD:己村@CD30'], 'and a new station in it')
few = plain(*old, ('己村', '2025年6月18日')); few[T][1] = few[T][1].replace('! 甲村\n| ', '! 甲村\n| [[甲村站]]、').replace('! 乙村\n| ', '! 乙村\n| [[乙村站]]、').replace('! 丙村\n| ', '! 丙村\n| [[丙村站]]、')
eq(S(few), ['+CD:己村@CD30'], 'bare names, with links to the railway stations beside a few')
own2 = "{{RenderStations|\n{| class{{=}}\"wikitable\"\n! 站名" + ''.join(f'\n|-\n| $${z}$$\n| 1.2\n| rowspan{{{{=}}}}"3"| 2020年12月23日' for z in Z.values()) + '\n|-\n| $$己村$$\n| 暂未开通\n|-\n| $$庚村$$\n| 3.4\n{{!}}}\n}}'
eq(S({T: [T, '{{Infobox rail line|status=营运中\n}}\n{{成都地铁30号线车站列表}}'], 'Template:成都地铁30号线车站列表': ['x', own2]}), ['+CD:庚村@CD30'], 'the way Ningbo writes its tables')
M = lambda r, d=None: S({T: [T, page()[T][1].replace('\n|}', '\n|-\n' + r + '\n|}')]}, d)
eq(M('| {{stl|成都地铁|己村}} || 1.2 || 2025年12月16日'), ['+CD:己村@CD30'], 'a station in the table that the app does not have')
eq(M('! [[己村（大学城）站|己村<br>（大学城）]]\n| 1277'), ['+CD:己村@CD30'], 'with a second name in brackets')
eq(M('| {{stl|成都地铁|己村}} || {{unknown|建设中}}'), [], 'but it is being built')
eq(M("| ''{{stl|成都地铁|己村}}'' || 1.2"), [], 'or in slanted letters')
eq(M('| <del>{{stl|成都地铁|己村}}</del> || 1.2'), [], 'or crossed out')
eq(M('| {{stl|成都地铁|己村}} || {{N/A|缓建}}'), [], 'or put off')
eq(M('| {{stl|成都地铁|己村}} || 2099年12月30日'), [], 'or opens later')
eq(M('| rowspan="2" | 预计2099年\n| {{stl|成都地铁|己村}}'), [], 'or is expected later')
eq(M('| rowspan=3 | 预计2099年\n| {{stl|成都地铁|己村}}\n|-\n| {{stl|成都地铁|庚村}}\n|-\n| {{stl|成都地铁|辛村}}\n|-\n| {{stl|成都地铁|壬村}}'), ['+CD:壬村@CD30'], 'a cell over three rows speaks for all three')
eq(M('| -{zh-cn:己村;zh-tw:巳村;}-站 || 1.2\n|-\n| [[-{己}-村站|-{己}-村]] || 1.2'), ['+CD:己村@CD30'], 'a name with markup for the two scripts')
eq(M('| {{stl|成都地铁|己村}} || （暂停运营）'), [], 'out of use, in brackets')
two = D(); two['stations'] += [dict(id='CD:' + z, zh=z, lines=['CD31']) for z in ('己村', '庚村', '辛村')]; two['lines'].append(dict(id='CD31', city='CD', kind='metro', name='Line 31', st=['CD:己村', 'CD:庚村', 'CD:辛村']))
eq(M('| {{stl|成都地铁|己村}}\n|-\n| {{stl|成都地铁|庚村}}\n|-\n| {{stl|成都地铁|辛村}}', two), [], 'trains that go on over a line which the app has')
eq(S({T: [T, page()[T][1].replace('\n|-\n| [[丙村', '\n|-\n| {{stl|成都地铁|己村}}\n|-\n| {{stl|成都地铁|庚村}}\n|-\n| {{stl|成都地铁|辛村}}\n|-\n| [[丙村')]}, two), ['+CD:己村@CD30', '+CD:庚村@CD30', '+CD:辛村@CD30'], 'but a gap between two of our stops is a mistake, also when the app has that station on another line')
br = D(); br['stations'] += [dict(id='CD:己村', zh='己村', lines=['CD30B'])]; br['lines'].append(dict(id='CD30B', city='CD', kind='metro', name='Line 30 (branch)', st=['CD:A', 'CD:B', 'CD:C', 'CD:D', 'CD:己村']))
eq([k for k in S({T: [T, page()[T][1].replace('\n|-\n| [[戊村', '\n|-\n| {{stl|成都地铁|己村}}\n|-\n| [[戊村')]}, br) if k[0] == '+'], [], 'the two branches of a line share a page: a stop on one of them is enough')
own = page()[T][1]
eq(S({T: [T, own + "\n{|" + ''.join(row(z) for z in ('寅村', '卯村', '辰村', '甲村')) + '\n|}']}), [], 'the table of another stretch is not about our line')
al = D(); al['stations'][4]['al'] = ['己村']
eq(M('| {{stl|成都地铁|己村}}', al), [], 'a second name that the app knows')
eq(S(page(status='停止营运')), ['@CD30'], 'the whole line stopped')
eq(LS.look(D(), {T: [T, '别的线路']})[0], {}, 'a page without our stations is no proof')
eq(LS.look(D(), {})[0], {}, 'no page, no proof')
LS.TITLE['CD30'] = T + '+成都地铁31号线'
two = {T: [T, page()[T][1].replace('[[戊村站|戊村]]', '')], '成都地铁31号线': ['成都地铁31号线', "{|" + row('戊村', '', '暂缓开通') + '\n|}']}
eq(LS.look(D(), two)[0], {'CD30': 'zh.wikipedia: ' + T + '、成都地铁31号线'}, 'a line that runs on over another line: both pages together')
eq(S(two), ['CD:E@CD30'], 'and signs are found on either')
eq(LS.look(D(), {T: two[T]})[0], {}, 'one of the two pages missing: no proof')
del LS.TITLE['CD30']
eq([LS.titles(dict(id='HKLR' + x, city='HK', kind='tram', name='Light Rail ' + x)) for x in ('505', '761P')], [['香港轻铁505线'], ['香港轻铁761P线']], 'Light Rail 761P is not the old 761')
eq(LS.norm('茘枝角站'), '荔枝角', 'two ways to write one letter')
eq(S({'碧江站': ['碧江站', '碧江站自2020年起停办客运。\n==历史==\n']}, D(x='碧江')), ['R:碧江@HSR'], 'a railway station without passenger trains')

eq(S({'长沙西站': ['长沙西站', '{{Infobox station\n| status = 改建中\n| closed = 2020年5月8日\n}}\n']}, D(x='长沙西')), ['R:长沙西@HSR'], 'one that is being rebuilt')
eq(S({'长沙站': ['长沙站', '{{Infobox station\n| status = 使用中\n| closed = \n| rebuilt = 1977年\n}}\n']}, D(x='长沙')), [], 'an old rebuilding is not a sign')

today = datetime.date(2027, 1, 10); on = lambda s: {'CD30': [s, 'x']}
Y = {'2026年铁路': ['2026年鐵路', '''== 事件 ==
=== 12月 ===
* {{flagicon|China}} '''+"\'\'\'12月1日\'\'\'"+'''：成都地铁30号线己村站开通。<ref>x</ref>
* {{flagicon|France}} '''+"\'\'\'12月2日\'\'\'"+'''：里昂有轨电车6号线延伸。
* '''+"\'\'\'12月14日\'\'\'"+'''：
** {{flagicon|China}}：[[无锡地铁4号线]]二期工程通车。
** {{flagicon|Spain}}：马德里。
* {{flagicon|China}}：宁波轨道交通10号线通车。
=== 1月 ===
* 1月5日：没有旗
== 参考资料 ==
''']}
eq(LS.events(Y), {'2026-12-01 成都地铁30号线己村站开通。': '2026-12-01', '2026-12-14 无锡地铁4号线二期工程通车。': '2026-12-14', '2026-12-31 宁波轨道交通10号线通车。': '2026-12-31'}, 'the list of the year: what opened, closed or was renamed in China')
B = lambda now=None, **k: len(LS.check(D(k.pop('st', 'ABCDE')), {**dict(lines=on('2027-01-01'), signs={}, answers={}, shut={}, events={}, again={}), **k}, datetime.date.fromisoformat(now) if now else today, lambda *a: None))
eq(B(), 0, 'confirmed last week: passes')
eq(B(lines={}), 1, 'a line nobody confirmed stops the release')
eq(B(lines=on('2026-06-01')), 1, 'so does one confirmed half a year ago')
eq(B(signs={'CD:B@CD30': ['grey row']}), 1, 'a sign without an answer stops it')
eq(B(signs={'CD:B@CD30': ['grey row']}, answers={'CD:B@CD30': ['open since 1 Jan: source', ['grey row']]}), 0, 'an answered one does not')
eq(B(signs={'CD:B@CD30': ['grey row', 'closed since March']}, answers={'CD:B@CD30': ['open since 1 Jan: source', ['grey row']]}), 1, 'until the page says something new about it')
eq(B(signs={'CD:B@CD30': ['grey row']}, st='ACDE'), 0, 'nor one for a stop that is not in the app')
eq(B(shut={'CD:B@CD30': 'not open'}), 1, 'a shut station in the app stops it')
eq(B(shut={'CD:B@CD30': 'not open'}, st='ACDE'), 0, 'taken out: passes')
eq(B(shut={'CD30': 'stopped'}), 1, 'a shut line in the app stops it')
eq(B(signs={'@CD30': ['stopped']}), 1, 'a sign about a whole line needs an answer too')
eq(B(signs={'?CD30': ['no table']}), 1, 'a line whose stations could not be compared stops it')
eq(B(signs={'+CD:己村@CD30': ['in the table']}), 1, 'a station that the app lacks stops it')
eq(B(signs={'+CD:己村@CD30': ['in the table']}, shut={'CD:己村@CD30': 'not open'}), 1, 'also when we have it as shut: the page now shows it as open')
eq(B(signs={'+CD:己村@CD30': ['in the table']}, shut={'CD:己村@CD30': 'not open'}, answers={'+CD:己村@CD30': ['the page is behind', ['in the table']]}), 0, 'answered: passes')
eq(B(again={'CD:己村@CD30': '2027-01-20'}), 0, 'to be looked at again later: passes until then')
eq(B(again={'CD:己村@CD30': '2027-01-20'}, now='2027-01-20'), 1, 'and stops on the day')
eq(B(signs={'+CD:己村@CD30': ['in the table']}, answers={'+CD:己村@CD30': ['the old name of 甲村', ['in the table']]}), 0, 'or why it is not in the app')
E = '2027-01-09 己村站开通。'
eq(B(events={E: '2027-01-09'}), 1, 'something opened yesterday and nobody looked')
eq(B(events={E: '2027-01-09'}, answers={E: ['in the app', []]}), 0, 'somebody did')
eq(B(events={E: '2027-01-11'}), 0, 'it opens tomorrow: not yet')
W = lambda why, **c: LS.unexplained(dict(cities=c, why=why))
eq(W({'renamed': ['CD only CD30 己村']}, CD=[['only', 'CD30', '己村']]), [], 'a known difference from OpenStreetMap with a reason')
eq(W({'renamed': ['CD only CD30 己村']}, CD=[['only', 'CD30', '己村'], ['also', 'CD30', '丁村']]), ['CD also CD30 丁村'], 'one without a reason is not known')
eq(W({'?': ['CD only CD30 己村'], ' ': ['CD also CD30 丁村']}, CD=[['only', 'CD30', '己村'], ['also', 'CD30', '丁村']]), ['CD only CD30 己村', 'CD also CD30 丁村'], '“?” is no reason')
eq(LS.keep({'renamed': ['CD only CD30 己村', 'CD only CD30 甲村']}, dict(CD=[['only', 'CD30', '己村'], ['also', 'CD30', '丁村']])), {'?': ['CD also CD30 丁村'], 'renamed': ['CD only CD30 己村']}, 'a new record keeps the reasons, drops what is gone and asks for the rest')
print('ERR ' + str(bad) if bad else 'ok'); sys.exit(1 if bad else 0)

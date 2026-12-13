# -*- coding: utf-8 -*-
"""Сборка итогового отчёта по учебной практике из шаблона студента."""
import os
import subprocess
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(BASE)
TPL = os.path.join(ROOT, "УчПр_Иванков_АА_ИКБО-22-24.docx")
OUT = os.path.join(ROOT, "УчПр_Иванков_АА_ИКБО-22-24_итог.docx")
FIGDIR = os.path.join(BASE, "docs", "figures")

doc = docx.Document(TPL)

# --- обрезаем всё после титульного листа ---
body = doc.element.body
cut = None
for child in list(body):
    if child.tag == qn('w:p'):
        texts = child.findall('.//' + qn('w:t'))
        txt = ''.join(t.text or '' for t in texts)
        if txt.strip() == 'Москва 2026 г.':
            cut = child
            break
assert cut is not None
node = cut.getnext()
while node is not None:
    nxt = node.getnext()
    if node.tag != qn('w:sectPr'):
        body.remove(node)
    node = nxt

# --- титульник: компактное форматирование как в шаблоне ---
def compact(p):
    pf = p.paragraph_format
    pf.line_spacing = 1.0
    pf.space_after = Pt(0)
    pf.space_before = Pt(0)
    pf.first_line_indent = Cm(0)
    for r in p.runs:
        if r.font.size is None:
            r.font.size = Pt(12)
    if not p.runs:
        ppr = p._p.get_or_add_pPr()
        rpr = ppr.find(qn('w:rPr'))
        if rpr is None:
            rpr = OxmlElement('w:rPr')
            ppr.append(rpr)
        sz = OxmlElement('w:sz'); sz.set(qn('w:val'), '24')
        rpr.append(sz)


for p in doc.paragraphs:
    compact(p)
for t in doc.tables:
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                compact(p)

# --- стили ---
st = doc.styles['Normal']
st.font.name = 'Times New Roman'
st.font.size = Pt(14)
st.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), 'Times New Roman')
pf = st.paragraph_format
pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
pf.line_spacing = 1.5
pf.first_line_indent = Cm(1.25)
pf.space_after = Pt(0)
pf.space_before = Pt(0)

for name, center in (('Heading 1', True), ('Heading 2', False)):
    h = doc.styles[name]
    h.font.name = 'Times New Roman'
    h.font.size = Pt(14)
    h.font.bold = True
    h.font.color.rgb = RGBColor(0, 0, 0)
    h.paragraph_format.alignment = (WD_ALIGN_PARAGRAPH.CENTER if center
                                    else WD_ALIGN_PARAGRAPH.LEFT)
    h.paragraph_format.first_line_indent = Cm(0)
    h.paragraph_format.line_spacing = 1.5
    h.paragraph_format.space_before = Pt(12)
    h.paragraph_format.space_after = Pt(6)
    h.paragraph_format.keep_with_next = True

code = doc.styles.add_style('Code', 1)
code.font.name = 'Courier New'
code.font.size = Pt(10)
code.paragraph_format.line_spacing = 1.0
code.paragraph_format.first_line_indent = Cm(0)
code.paragraph_format.space_after = Pt(0)

fig_no = 0
tbl_no = 0


def P(text, bold=False, center=False, indent=True):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    if center:
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if not indent:
        p.paragraph_format.first_line_indent = Cm(0)
    return p


def H1(text):
    doc.add_paragraph(text, style='Heading 1')


def H2(text):
    doc.add_paragraph(text, style='Heading 2')


def PAGEBREAK():
    p = doc.add_paragraph()
    p.add_run().add_break(docx.enum.text.WD_BREAK.PAGE)


def TBL(caption, headers, rows):
    global tbl_no
    tbl_no += 1
    c = doc.add_paragraph()
    c.paragraph_format.first_line_indent = Cm(0)
    c.add_run('Таблица %d — %s' % (tbl_no, caption))
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'
    for i, htext in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ''
        r = cell.paragraphs[0].add_run(htext)
        r.bold = True
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ''
            cells[i].paragraphs[0].add_run(str(val))
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.first_line_indent = Cm(0)
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
                for r in p.runs:
                    r.font.size = Pt(12)
                    r.font.name = 'Times New Roman'
    doc.add_paragraph()
    return tbl_no


def FIG(path, caption, width=16):
    global fig_no
    fig_no += 1
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.add_run().add_picture(path, width=Cm(width))
    c = doc.add_paragraph()
    c.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.first_line_indent = Cm(0)
    c.add_run('Рисунок %d — %s' % (fig_no, caption))
    return fig_no


def SHOT(caption, what):
    global fig_no
    fig_no += 1
    img = os.path.join(BASE, 'pictures', 'ris%02d.png' % fig_no)
    if os.path.exists(img):
        p = doc.add_paragraph()
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.add_run().add_picture(img, width=Cm(16))
    else:
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        r = p.add_run('[МЕСТО ДЛЯ СКРИНШОТА: %s]' % what)
        r.bold = True
    c = doc.add_paragraph()
    c.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.first_line_indent = Cm(0)
    c.add_run('Рисунок %d — %s' % (fig_no, caption))
    return fig_no


def CODEFILE(path, title):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.add_run(title).bold = True
    with open(path, encoding='utf-8') as f:
        for line in f.read().splitlines():
            cp = doc.add_paragraph(style='Code')
            cp.add_run(line if line else ' ')


def toc():
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run('СОДЕРЖАНИЕ')
    r.bold = True
    r.font.size = Pt(14)
    p2 = doc.add_paragraph()
    run = p2.add_run()
    fld = OxmlElement('w:fldChar'); fld.set(qn('w:fldCharType'), 'begin')
    run._r.append(fld)
    run2 = p2.add_run()
    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = ' TOC \\o "1-2" \\h \\z \\u '
    run2._r.append(instr)
    run3 = p2.add_run()
    fld2 = OxmlElement('w:fldChar'); fld2.set(qn('w:fldCharType'), 'separate')
    run3._r.append(fld2)
    p2.add_run('Обновите поле содержания в Word (F9).')
    run4 = p2.add_run()
    fld3 = OxmlElement('w:fldChar'); fld3.set(qn('w:fldCharType'), 'end')
    run4._r.append(fld3)


# ============================== ТИТУЛ уже есть ==============================
PAGEBREAK()
P('УДК 004.4', indent=False)
H1('АННОТАЦИЯ')
P('Иванков А.А. Отчёт по учебной практике на тему «Разработка игр по заказу '
  'внешнего издателя». – М.: РТУ МИРЭА, 2026. – XX с.')
P('Ключевые слова: ИГРОВАЯ ИНДУСТРИЯ, ИЗДАТЕЛЬ, КОНТРАКТНАЯ РАЗРАБОТКА, UNITY, '
  'GIT, БИЗНЕС-ПРОЦЕСС, MILESTONE, ПРИЁМКА СБОРОК, PYTHON, JAVA, POSTGRESQL.')
P('Цель работы – спроектировать и реализовать систему учёта milestone-сборок и '
  'приёмки игры внешним издателем, автоматизирующую основной бизнес-процесс '
  'студии контрактной разработки. В отчёте приведены результаты всех этапов '
  'практики: обзор предметной области и истории бизнес-процесса в РФ, модель '
  'процесса в нотации BPMN, логическая и физическая модели данных, алгоритмы '
  'приёмки сборок с блок-схемами, процедурная реализация на Python и '
  'объектно-ориентированная на Java, тестовые сценарии и результаты тестирования, '
  'оценка качества кода и организация хранения проекта в Git-репозитории.')
H1('ABSTRACT')
P('Ivankov A.A. Report on educational practice on the topic "Development of games '
  'commissioned by an external publisher". – M.: RTU MIREA, 2026. – XX p.')
P('Keywords: GAME INDUSTRY, PUBLISHER, CONTRACT DEVELOPMENT, UNITY, GIT, BUSINESS '
  'PROCESS, MILESTONE, BUILD ACCEPTANCE, PYTHON, JAVA, POSTGRESQL.')
P('The purpose of the work is to design and implement a system for tracking '
  'milestone builds and their acceptance by an external publisher, automating the '
  'main business process of a contract development studio. The report covers all '
  'practice stages: a review of the subject area and the history of the business '
  'process in Russia, a BPMN model of the process, logical and physical data '
  'models, acceptance algorithms with flowcharts, a procedural implementation in '
  'Python and an object-oriented one in Java, test scenarios and test results, code '
  'quality assessment and project storage in a Git repository.')
PAGEBREAK()
toc()
PAGEBREAK()
H1('ВВЕДЕНИЕ')
P('Учебная практика проходила на кафедре игровой индустрии Института '
  'информационных технологий РТУ МИРЭА в течение осеннего семестра 2026/2027 '
  'учебного года. Тема практики – «Разработка игр по заказу внешнего издателя». '
  'Цель практики – разобрать основной бизнес-процесс студии, которая делает игры '
  'по контракту с издателем, и спроектировать информационную систему, '
  'автоматизирующую часть этого процесса: учёт milestone-сборок и их приёмку '
  'издателем.')
P('Объект исследования – деятельность студии-разработчика игр, работающей по '
  'модели контрактной разработки (work-for-hire) с внешним издателем. Предмет '
  'исследования – основной бизнес-процесс студии (цикл разработки игры от '
  'контракта до релиза) и операции этого процесса, которые можно автоматизировать.')
P('Задачи практики по этапам:')
P('– освоить среду разработки и систему контроля версий, обследовать предметную '
  'область по открытым источникам, описать историю и текст основного '
  'бизнес-процесса, выполнить перевод иностранного источника и собрать список '
  'литературы (исследовательский этап);')
P('– построить модель бизнес-процесса в принятой нотации, выделить '
  'автоматизируемые операции, разработать логическую модель данных и алгоритмы '
  'с блок-схемами, реализовать их процедурно на Python (аналитический этап);')
P('– спроектировать классы и иерархии, реализовать решение на Java, сопоставить '
  'две реализации, описать команду по Agile/Scrum и требования рынка труда '
  '(организационный и объектно-ориентированный этап);')
P('– построить физическую модель данных в СУБД, составить тестовые сценарии, '
  'найти и исправить ошибки, оценить качество кода и организовать хранение '
  'кода, данных и документации (проектный этап и тестирование).')
P('Отчёт построен по этапам практики: раздел 1 – исследовательский этап, '
  'раздел 2 – аналитический, раздел 3 – организационный и объектно-ориентированный, '
  'раздел 4 – проектный этап и тестирование. Листинги программ вынесены в '
  'приложения А–В.')

# ============================== 1 ==============================
H1('1. ИССЛЕДОВАТЕЛЬСКИЙ ЭТАП')
H2('1.1. Освоение среды разработки и системы контроля версий')
P('Для разработки игровых проектов по заказу издателя в качестве основного '
  'инструмента выбрана связка Visual Studio 2022 и Unity 6 с языком C#: Unity '
  'остаётся одной из самых распространённых платформ для контрактной разработки '
  'мобильных и кроссплатформенных игр и поддерживает целевые платформы издателя '
  '(iOS, Android, PC, консоли). В процессе практики были освоены и настроены '
  'следующие инструменты:')
P('– Visual Studio 2022 и расширение Visual Studio Tools for Unity: отладка '
  'игровой логики, точки останова, автодополнение C#-кода;')
P('– Rider for Unity как альтернативная среда: статический анализ и рефакторинг '
  'при работе с большой кодовой базой контрактного проекта;')
P('– Unity Profiler и Memory Profiler: поиск узких мест по CPU/GPU и утечек '
  'памяти, что важно при сдаче билдов издателю с требованиями к '
  'производительности;')
P('– Docker: локальные изолированные среды для тестирования серверной части '
  '(матчмейкинг, статистика, внутриигровые покупки);')
P('– Git и GitHub: модель ветвления GitFlow (main, develop, feature/*, release/*, '
  'hotfix/*), практика Conventional Commits, Git LFS для бинарных ассетов '
  '(текстуры, модели, аудио), Code Review через Pull Requests [11, 12]. Проект практики '
  'ведётся в Git-репозитории, история коммитов показана в разделе 4.5 '
  '(рисунок 16);')
P('– PostgreSQL, pgAdmin и DBeaver: проектирование схемы БД и SQL-запросы '
  '(физическая модель в разделе 4.1); Redis изучен как типовое решение для '
  'кэширования сессий и лидербордов.')
P('Работа с кодом велась в IDE IntelliJ IDEA (Java-часть проекта) и Visual Studio '
  'Code; вид среды разработки с открытым проектом приведён на рисунке 1.')
SHOT('Проект практики в среде разработки (IntelliJ IDEA или VS Code)',
     'открыть папку milestone-acceptance-system/java в IDE, чтобы было видно '
     'дерево файлов tracker и открытый класс; снять окно IDE')
H2('1.2. История развития основного бизнес-процесса в РФ в XXI веке')
P('Анализ предметной области студии, разрабатывающей игры по заказу внешнего '
  'издателя, невозможен без понимания эволюции модели контрактной разработки '
  '(work-for-hire) в российской игровой индустрии. В XXI веке этот вид '
  'деятельности прошёл несколько этапов, каждый из которых был связан с '
  'изменениями рынка и технологий. Хронология ниже опирается на датированные '
  'источники: обзор рынка TAdviser [5], исследование Smart Ranking [6], '
  'академический обзор Савкина [4] и материалы о господдержке [8].')
P('Первый этап (2000–2008 гг.) – зарождение аутсорсинга. Российская игровая '
  'индустрия находилась в стадии становления: обзорные материалы относят её '
  'формирование как сектора экономики к 2000-м годам [4, 5]. Крупные западные '
  'издатели привлекали российские команды к отдельным задачам – 3D-модели, '
  'текстуры, анимации, портирование игр. Контрактная разработка полного цикла '
  'встречалась редко. Основными инструментами были проприетарные движки '
  '(RenderWare, Gamebryo) и собственные разработки студий, контроль версий '
  'ограничивался SVN или файловым обменом.')
P('Второй этап (2008–2014 гг.) – переход к полному циклу и появление Unity. '
  'С выходом Unity 3.x и распространением free-to-play российские студии начали '
  'предлагать издателям разработку полного цикла. Бизнес-процесс стал '
  'формализованным: продюсеры со стороны студии и издателя, milestone-приёмка, '
  'системы управления задачами (Jira, Redmine), первые пайплайны автосборки. '
  'Риски самой модели work-for-hire в этот период подробно разобрал Дж. Портноу '
  '(студия Divide by Zero) в статье 2009 года [10]: студия рискует потерять '
  'фокус и превратиться в «контрактный дом», поэтому контрактные проекты нужно '
  'отбирать и организационно отделять от собственных. Перевод фрагмента этой '
  'статьи приведён в разделе 1.4.')
P('Третий этап (2014–2020 гг.) – профессионализация и выход на международный '
  'рынок. Российские студии выполняли заказы издателей Европы, США и Азии; '
  'основными инструментами стали Unity и Unreal Engine. Бизнес-процесс '
  'интегрировался с издательскими пайплайнами: Perforce Helix Core и Git LFS для '
  'бинарных ассетов, CI/CD (Jenkins, TeamCity) для сборок под целевые платформы. '
  'По хронологии TAdviser, к 2019 году на российском рынке присутствовало пять '
  'платформ дистрибуции игр [5] – инфраструктура сбыта оставалась ограниченной, '
  'что усиливало зависимость студий от издательских каналов.')
P('Четвёртый этап (2020–2026 гг.) – консолидация, импортозамещение и господдержка. '
  'Пандемия ускорила переход к удалённым командам и облачным пайплайнам. После '
  '2022 года начали быстро развиваться отечественные платформы дистрибуции '
  '(VK Play, RuStore): по данным TAdviser, к 2025 году их число выросло до 14, '
  'а выручка платформ дистрибуции достигла 17,2 млрд рублей [5]. Государство '
  'стало финансировать разработку через гранты Института развития интернета: '
  'с 2025 года заявки принимаются на проекты с циклом до 5–6 лет, грант '
  'покрывает до 50% бюджета [8]. Рынок рос: по обзору Савкина, объём рынка '
  '(потребительские расходы на игры и внутриигровой контент) составил 176 млрд '
  'рублей в 2023 году и 186,6 млрд в 2024 году (+6,1%) [4]; оценки объёма рынка '
  'у разных исследований расходятся из-за различий в методике подсчёта, '
  'поэтому каждая цифра здесь приводится с источником и годом, а прогноз '
  'на 2025 год составляет около 200 млрд рублей [7]. Выручка топ-50 российских '
  'gamedev-компаний в 2024 году составила 64,6 млрд рублей (+32% к 2023 году); '
  'быстрее всех росли компании аутсорсинга полного цикла – например, '
  '«Криста»: 3,5 млрд рублей выручки за 2024 год, +275% к 2023 году, за счёт '
  'спроса на разработку «под ключ» со стороны ритейлеров и банков [6]. '
  'Отдельно от расходов потребителей считается доход компаний: по данным '
  'Агентства креативных индустрий Москвы (сентябрь 2026), выручка российских '
  'компаний, занятых в сфере видеоигр (разработчики, издатели и смежные '
  'сегменты – движки и инструменты, киберспорт, платформы дистрибуции, '
  'технические операторы), в 2025 году составила 206,7 млрд рублей '
  '(+16% к 2024 году) [5]. Эта величина и 175 млрд рублей потребительских '
  'расходов за 2025 год по исследованию РВИ и НАФИ (февраль 2026) [5] '
  'измеряют разные потоки – доход компаний и расходы игроков, – поэтому '
  'напрямую не сравниваются. '
  'Одновременно растёт технологичность процессов: по обзору [4], инструменты '
  'ИИ используют около 80% студий; структуру аудитории и расходов геймеров '
  'подтверждает white paper АРИР [9].')
P('Связь с темой практики. Хронология показывает, что приёмка milestone-сборок '
  'и отчётность перед издателем остаются ядром контрактного бизнес-процесса, а '
  'рост рынка и числа заказов увеличивает нагрузку на эти операции. Это '
  'обосновывает задачу практики – автоматизацию учёта сборок, критериев приёмки '
  'и решений издателя. Нормативную базу разработки безопасного ПО задаёт '
  'ГОСТ Р 56939-2024 [2], процессы жизненного цикла – ISO/IEC 12207 [3].')
H2('1.3. Описание основного бизнес-процесса и порядок приёмки milestone-сборок')
P('Основной бизнес-процесс – «Цикл разработки игры по заказу внешнего '
  'издателя»: от подписания контракта до релиза и пост-релизной поддержки.')
P('Участники процесса:')
P('– издатель (заказчик): формулирует требования, утверждает концепцию и ТЗ, '
  'принимает milestone-билды, финансирует разработку, контролирует сроки и бюджет;')
P('– продюсер студии: управляет проектом, координирует команду, ведёт '
  'переговоры с издателем, отвечает за сроки и бюджет;')
P('– команда разработки: программисты (геймплей, движок, UI, бэкенд), художники, '
  'геймдизайнеры, QA-инженеры, звукорежиссёры;')
P('– технический директор: архитектура, выбор технологий, качество кода, '
  'производительность и сборка билдов.')
P('Входы процесса: контракт с издателем, техническое задание, концепт-документ '
  '(GDD), референсы, требования к целевым платформам, бюджет и сроки, '
  'milestone-план. Выходы: готовые билды игры, исходный код и ассеты, '
  'документация, отчёты и акты milestone-приёмки, пост-релизные патчи.')
P('Декомпозиция процесса: пре-продакшн (контракт, команда, прототип vertical '
  'slice, утверждение GDD и milestone-плана, настройка репозитория и CI/CD); '
  'продакшн (итеративная разработка, регулярные сборки и доставка издателю, '
  'внутренний QA и плейтесты, еженедельные отчёты); milestone-приёмка (Alpha, '
  'Beta, Gold); полировка и оптимизация; релиз и пост-релизная поддержка '
  '(метрики, патчи, поддержка).')
P('Порядок согласования этапов и приёмки milestone-сборок уточнён по замечанию '
  'руководителя и выглядит так:')
P('1) студия готовит сборку и отчёт о внутреннем тестировании по критериям '
  'milestone, зафиксированным в контракте;')
P('2) продюсер передаёт сборку и отчёт издателю и фиксирует дату передачи;')
P('3) издатель проверяет сборку по критериям: обязательные (критические) '
  'критерии должны быть выполнены все, плюс достигнут порог готовности этапа '
  '(Alpha – 50%, Beta – 80%, Gold – 100%);')
P('4) издатель в согласованный контрактом срок оформляет решение: акт приёмки '
  'или перечень замечаний с отказом;')
P('5) при замечаниях студия дорабатывает сборку и сдаёт её повторно; цикл '
  'повторяется до приёмки;')
P('6) приёмка milestone закрывает этап работ; оплата этапа по контракту '
  'привязана к акту приёмки.')
P('Входные и выходные документы каждого этапа приведены в таблице 1.')
TBL('Входные и выходные документы этапов milestone-приёмки',
    ['Этап', 'Входные документы', 'Выходные документы', 'Кто принимает'],
    [
        ['Пре-продакшн', 'Контракт, ТЗ, GDD, референсы',
         'Утверждённый milestone-план, настроенный репозиторий и CI/CD',
         'Издатель и продюсер студии'],
        ['Alpha', 'Билд vertical slice, отчёт о внутреннем тестировании',
         'Акт приёмки Alpha или перечень замечаний', 'Издатель'],
        ['Beta', 'Feature-complete билд, отчёт QA, материалы локализации',
         'Акт приёмки Beta или перечень замечаний', 'Издатель'],
        ['Gold', 'Релиз-кандидат, отчёт о производительности, документация',
         'Акт приёмки Gold Master или перечень замечаний', 'Издатель'],
        ['Пост-релиз', 'Метрики, баг-репорты, запросы издателя',
         'Патчи, обновления контента, отчёты о поддержке',
         'Издатель и служба поддержки'],
    ])
H2('1.4. Перевод фрагмента иностранного источника')
P('Источник перевода: Portnow J. Opinion: How To Tackle Work For Hire // '
  'Game Developer, 25.06.2009 [10]. Статья старше трёх лет, но она является '
  'объектом перевода по заданию практики, поэтому включена в список источников '
  'как исключение; остальные источники списка – 2023–2026 годов.')
P('Оригинал текста (English):', bold=True, indent=False)
EN = """One of the toughest questions for any startup developer is whether or not they should do work for hire. It provides revenue, which can look awfully appealing at times, but it can be a big distraction from the reason you started the company in the first place. A little backstory: Ever since we opened up our iPhone division, we've been flooded with requests to do work for hire. Not just iPhone games, but everything. Up until recently, I had dismissed offers of work for hire out of hand: I tended to consider contract work a pernicious trap. Of course, something strange started happening when such work came in in volume. We got work for hire offers that I actually thought were neat -- by which I mean we got work for hire offers that were interesting and compelling, independent of what they paid... work I'd be doing in house if I had thought of it first. Eventually, the temptation was too great and I caved and started taking some of these offers. Below I'll detail what we've done to make contract work as positive as possible for the company, what we've done wrong, and what I feel is unavoidable.

The Problem

I've seen many studios begin doing work for hire because they needed capital and end up losing focus. They become work for hire houses that die out in a few years without ever accomplishing what they started their studio to do. When I began taking on work for hire I told myself I had to do the following things: 1. Distract as little as possible from the main endeavor. 2. Keep employees satisfied with their jobs (not have them feel like they're being relegated to 'lame' work for hire work). 3. Have the work for hire more than pay for itself (this one sounds very basic, but I'll explain below) 4. Add value to the company.

Establish a New Division: After the first project, when we decided we were going to really start doing work for hire, we established a new division of the company for it, wholly separate from the core development team working on the main project. This had the advantage of minimizing the distraction from the main project and allowed us to establish new standards and guidelines specific to the work for hire division. It also allowed us to offer a different pay scale for the work for hire team (they get less salary but they get time allotted to work on personal project which Divide by Zero helps publish and which they get the lion's share of the revenue from, on occasion they also get part of the rev share from the projects they work on). When I say Divide by Zero is going to do something, I don't believe in total subcontracting. I believe the quality of the work and the dynamics of the team are simply better built up over time in house. This has the disadvantage of keeping people on salary. This means that the division has a fixed cost per month, which either has to be covered by work for hire or we have to take a loss: which means that it's takes a lot of will to remember to...

Choose Work Carefully: Up until this point we've been an entirely equity financed company, this means that we aren't relying on work for hire to survive. I've seen many studios which will just haphazardly take absolutely everything that comes their way, sometimes because they need it to survive, sometimes because they don't know when other work will become available (and sometimes because they just get caught up in the whole contract work thing and don't take a step back and look at why they are doing it). This is fatal. We're very careful about what we choose to take: we probably reject work for hire offers on a 6:1 ratio. It was incredibly difficult to take a step back and say, "I'd rather take a loss on the work for hire division and give them more time to work on personal projects in any given month than take the wrong work." But I believe it's one of the best decisions we've made regarding this part of our business.

Ask Who Wants to do a Project: One of the core requirements for us to take on any particular work for hire venture is to make sure that we have people who are excited and passionate about doing that particular work. Before I accept anything I go to the work for hire division and say, "We've got _____ coming up, who wants to work on it." If I get back a positive response from a group of people with the required skill set and I believe they have the time in their schedule I greenlight the project, otherwise it's a no-go, even if management is interested in doing it. Not only does this increase the quality of work we turn out (in my opinion), this keeps morale very high in the work for hire division and actually makes it easier to get things done."""
for par in EN.split('\n\n'):
    P(par)
P('Перевод на русский язык:', bold=True, indent=False)
RU = """Один из самых сложных вопросов для любого начинающего разработчика — стоит ли ему браться за контрактную разработку (work for hire). Она приносит доход, что порой выглядит крайне заманчиво, но может серьёзно отвлекать от той причины, по которой вы вообще основали компанию. Немного предыстории: с тех пор как мы открыли наше подразделение по разработке для iPhone, нас буквально завалили запросами на контрактную разработку. Причём не только игр для iPhone, а вообще всего. До недавнего времени я с ходу отвергал предложения о контрактной работе: я склонен был считать такую работу коварной ловушкой. Конечно, когда такие предложения пошли потоком, начало происходить нечто странное. Нам стали поступать предложения о контрактной разработке, которые я находил действительно интересными — то есть такими, которые были бы интересны и привлекательны независимо от оплаты... работой, которой я занимался бы внутри студии, если бы сам до неё додумался. В конце концов соблазн оказался слишком велик, я сдался и начал брать некоторые из этих предложений. Ниже я подробно расскажу о том, что мы сделали, чтобы контрактная работа была максимально полезной для компании, что мы сделали неправильно и что, по моему мнению, неизбежно.

Проблема

Я видел много студий, которые начинали заниматься контрактной разработкой из-за нехватки капитала и в итоге теряли фокус. Они превращались в «контрактные дома», которые через несколько лет умирали, так и не достигнув того, ради чего студия создавалась. Когда я начал брать контрактную работу, я сказал себе, что должен соблюдать следующее: 1. Как можно меньше отвлекаться от основного дела. 2. Сохранять удовлетворённость сотрудников работой (чтобы они не чувствовали, что их сослали на «унылую» контрактную работу). 3. Чтобы контрактная работа окупала себя с лихвой (звучит банально, но ниже я объясню). 4. Приносить пользу компании.

Создайте новое подразделение: После первого проекта, когда мы решили всерьёз заняться контрактной разработкой, мы создали в компании отдельное подразделение для неё, полностью независимое от основной команды, работающей над главным проектом. Это дало преимущество: минимизировало отвлечение от основного проекта и позволило установить новые стандарты и правила, специфичные для контрактного подразделения. Это также позволило предложить иную шкалу оплаты для контрактной команды (они получают меньшую зарплату, но им выделяется время на личные проекты, которые Divide by Zero помогает издавать и львиную долю выручки от которых получают они; иногда они также получают часть прибыли от проектов, над которыми работают). Когда я говорю, что Divide by Zero что-то сделает, я не верю в полный субподряд. Я считаю, что качество работы и динамика команды просто лучше выстраиваются со временем внутри компании. У этого есть недостаток: люди остаются на зарплате. Это означает, что у подразделения есть фиксированные расходы в месяц, которые либо покрываются контрактной работой, либо мы несём убытки: а значит, требуется немало силы воли, чтобы помнить о...

Тщательно выбирайте работу: До этого момента мы были компанией, полностью финансируемой за счёт собственного капитала, то есть мы не полагались на контрактную работу для выживания. Я видел много студий, которые бездумно берут абсолютно всё, что им предлагают, иногда потому что им нужно выжить, иногда потому что они не знают, когда появится другая работа (а иногда просто потому, что увлеклись контрактной работой и не остановились, чтобы посмотреть, зачем они это делают). Это фатально. Мы очень тщательно подходим к выбору: вероятно, мы отвергаем предложения о контрактной разработке в соотношении 6:1. Было невероятно трудно отстраниться и сказать: «Я лучше понесу убытки в контрактном подразделении и дам им больше времени на личные проекты в любом конкретном месяце, чем возьму неподходящую работу». Но я считаю, что это одно из лучших решений, которые мы приняли в отношении этой части нашего бизнеса.

Спросите, кто хочет работать над проектом: Одно из ключевых требований для нас при взятии любого конкретного контрактного проекта — убедиться, что у нас есть люди, которые воодушевлены и увлечены именно этой работой. Прежде чем что-либо принять, я иду в контрактное подразделение и говорю: «У нас намечается _____, кто хочет над этим поработать?» Если я получаю положительный отклик от группы людей с нужными навыками и считаю, что у них есть время в графике, я даю проекту зелёный свет, иначе — отказ, даже если руководство заинтересовано в его выполнении. Это не только повышает качество нашей работы (по моему мнению), но и поддерживает очень высокий моральный дух в контрактном подразделении и фактически облегчает выполнение задач."""
for par in RU.split('\n\n'):
    P(par)

# ============================== 2 ==============================
H1('2. АНАЛИТИЧЕСКИЙ ЭТАП')
H2('2.1. Модель основного бизнес-процесса в нотации BPMN')
P('Для моделирования выбрана нотация BPMN 2.0: она понятна и студии, и '
  'издателю, поддерживает дорожки (пулы/лейны) для разделения ответственности '
  'и шлюзы для ветвлений. Смоделирован ключевой участок процесса – приёмка '
  'milestone-сборки (рисунок 2).')
P('На модели две дорожки: «Студия-разработчик» и «Издатель». Студия готовит '
  'сборку и отчёт о тестировании и передаёт их издателю (поток сообщений). '
  'Издатель проверяет критерии приёмки; шлюз «Критерии выполнены?» ветвит '
  'процесс: при успехе сборка принимается и подписывается акт (конечное '
  'событие), иначе замечания возвращаются студии (поток сообщений), студия '
  'дорабатывает сборку и цикл повторяется. Именно этот цикл автоматизируется '
  'в программном решении практики.')
FIG(os.path.join(FIGDIR, 'bpmn_acceptance.png'),
    'Модель процесса приёмки milestone-сборки в нотации BPMN')
H2('2.2. Выявление автоматизируемых операций')
P('По модели процесса выделены операции, которые выполняются регулярно и '
  'по формальным правилам, а значит поддаются автоматизации. Они перечислены '
  'в таблице 2; для каждой указано, где она реализована в проекте.')
TBL('Автоматизируемые операции бизнес-процесса',
    ['Операция', 'Как автоматизируется', 'Реализация в проекте'],
    [
        ['Расчёт прогресса milestone', 'Подсчёт выполненных критериев по последней сборке',
         'Python: milestone_progress; SQL: запрос 1'],
        ['Проверка готовности сборки к сдаче', 'Сравнение с порогом этапа и проверка обязательных критериев',
         'Python: check_build; SQL: запрос 2'],
        ['Решение о приёмке сборки', 'Формирование решения и причин отказа по правилам контракта',
         'Python: accept_build; Java: Publisher.accept'],
        ['Контроль сроков milestone', 'Поиск этапов с прошедшим сроком без приёмки',
         'Python: overdue_milestones; SQL: запрос 3'],
        ['Отчёт о состоянии проекта издателю', 'Сборка сводки по этапам, сборкам и решениям',
         'Python: project_report; Java: Project.report'],
        ['Хранение истории приёмки', 'Журнал решений издателя с датами и комментариями',
         'SQL: таблица acceptance, запрос 4'],
    ])
H2('2.3. Логическая модель данных предметной области')
P('Логическая модель выделена из описания процесса и автоматизируемых '
  'операций. Сущности:')
P('– PROJECT – проект контрактной разработки (название, издатель, дата '
  'контракта);')
P('– MILESTONE – этап плана (тип alpha/beta/gold, срок, порог приёмки, статус); '
  'связан с PROJECT отношением «один ко многим»;')
P('– CRITERION – критерий приёмки этапа (название, признак обязательности); '
  'связан с MILESTONE «один ко многим»;')
P('– BUILD – сборка игры (версия, дата, статус); связана с MILESTONE '
  '«один ко многим»;')
P('– BUILD_CRITERION – результат проверки критерия в сборке (выполнен/нет); '
  'связующая сущность между BUILD и CRITERION, обе связи «один ко многим»;')
P('– ACCEPTANCE – решение издателя по сборке (дата, решение, комментарий); '
  'связана с BUILD «один ко многим».')
P('Схема логической модели с атрибутами и кардинальностями приведена на '
  'рисунке 3.')
FIG(os.path.join(FIGDIR, 'er_logical.png'), 'Логическая модель данных (ER-диаграмма)')
H2('2.4. Алгоритмы решения задачи, их схемы и оценка сложности')
P('Алгоритм 1 – расчёт прогресса milestone. Вход: milestone и его последняя '
  'сборка. Шаги: если сборок нет – прогресс 0; иначе подсчитать число '
  'выполненных критериев met перебором списка критериев; если критериев нет – '
  'прогресс 0 (защита от деления на ноль); иначе прогресс = met / total × 100. '
  'Блок-схема приведена на рисунке 4. Сложность O(n), где n – число критериев '
  'этапа: один проход по списку.')
FIG(os.path.join(FIGDIR, 'flowchart_progress.png'),
    'Блок-схема алгоритма расчёта прогресса milestone', width=11)
P('Алгоритм 2 – решение о приёмке сборки. Вход: сборка, её milestone, '
  'результаты проверки критериев. Шаги: найти невыполненные обязательные '
  'критерии и добавить их в причины отказа; вычислить прогресс сборки; если '
  'прогресс ниже порога этапа – добавить причину отказа; если список причин '
  'пуст – сборка принята, иначе отклонена с перечнем причин. Блок-схема '
  'приведена на рисунке 5. Сложность O(n): два прохода по критериям '
  '(обязательные и подсчёт прогресса).')
FIG(os.path.join(FIGDIR, 'flowchart_accept.png'),
    'Блок-схема алгоритма приёмки сборки', width=11)
P('Алгоритм 3 – поиск просроченных milestone. Вход: список этапов и расчётная '
  'дата. Шаги: для каждого этапа сравнить срок с расчётной датой (строго '
  'меньше – день срока ещё не просрочка) и проверить, что этап не принят; '
  'статус этапа определяется по решениям по его сборкам. Сложность '
  'O(m·b·n), где m – число этапов, b – число сборок этапа, n – число '
  'критериев: статус пересчитывается по сборкам. При небольших m, b, n это '
  'допустимо; в СУБД та же операция выполняется одним запросом с агрегацией '
  '(раздел 4.1).')
P('Сводная оценка сложности алгоритмов приведена в таблице 3.')
TBL('Оценка вычислительной сложности алгоритмов',
    ['Алгоритм', 'Вход', 'Выход', 'Сложность'],
    [
        ['Прогресс milestone', 'Критерии этапа, последняя сборка', 'Процент выполнения', 'O(n)'],
        ['Приёмка сборки', 'Сборка, критерии, порог этапа', 'Решение и причины отказа', 'O(n)'],
        ['Просроченные milestone', 'Этапы, сборки, расчётная дата', 'Список просроченных этапов', 'O(m·b·n)'],
    ])
H2('2.5. Процедурная реализация алгоритмов на Python')
P('Процедурная версия реализована в модуле python/tracker.py без классов: '
  'данные хранятся в словарях и списках и загружаются из data/sample_data.json, '
  'логика оформлена функциями milestone_progress, check_build, accept_build, '
  'milestone_status, overdue_milestones, project_report. Демонстрационный '
  'сценарий python/main.py выводит прогресс этапов, решения по сборкам, '
  'просроченные этапы и отчёт для издателя.')
P('Результат прогона на демонстрационных данных (рисунок 6): Alpha – 80% '
  '(порог 50%), сборка 0.1 принята; Beta – 100% по последней сборке, сборка 0.5 '
  'отклонена (66,7% ниже порога 80%), сборка 0.6 принята; Gold – 83,3%, '
  'сборка 0.9 отклонена (не выполнен обязательный критерий производительности '
  'и прогресс ниже 100%); на расчётную дату 13.12.2026 просрочен этап Gold. '
  'Полный листинг – в приложении А.')
SHOT('Прогон процедурной версии на Python (консоль)',
     'выполнить python python/main.py из папки репозитория и снять вывод '
     'целиком, чтобы были видны все четыре блока')

# ============================== 3 ==============================
H1('3. ОРГАНИЗАЦИОННЫЙ И ОБЪЕКТНО-ОРИЕНТИРОВАННЫЙ ЭТАП')
H2('3.1. Проектирование классов, иерархий наследования и интерфейсов')
P('Объектно-ориентированная версия проектировалась вокруг тех же сущностей, '
  'что и логическая модель. Базовый абстрактный класс Milestone хранит название, '
  'срок и список критериев и объявляет абстрактный метод requiredProgress(); '
  'наследники AlphaMilestone, BetaMilestone и GoldMilestone задают пороги '
  'приёмки 50, 80 и 100 процентов. Наследование здесь оправдано: этапы '
  'отличаются только правилом приёмки, остальное поведение общее.')
P('Интерфейс Acceptable (метод accept) описывает того, кто принимает сборки: '
  'его реализует класс Publisher. Интерфейс Reportable (метод report) описывает '
  'то, что умеет формировать отчёт: его реализует класс Project. Класс Build '
  'хранит результаты проверки критериев и умеет считать прогресс и списки '
  'невыполненных критериев; класс AcceptanceResult хранит решение и причины '
  'отказа. Диаграмма классов приведена на рисунке 7.')
FIG(os.path.join(FIGDIR, 'uml_classes.png'), 'Диаграмма классов Java-версии (UML)')
H2('3.2. Реализация решения на Java')
P('Реализация находится в каталоге java/src/tracker (10 файлов). Компиляция '
  'выполняется JDK 21 с флагом --release 8, то есть код совместим с Java 8; '
  'компиляция проходит без ошибок. Демонстрационный класс Main строит тот же '
  'сценарий, что и Python-версия, и выводит те же результаты (рисунок 8): '
  'это подтверждает эквивалентность двух реализаций. Листинги – в приложении Б.')
SHOT('Прогон ООП-версии на Java (консоль)',
     'скомпилировать и запустить tracker.Main командами из README и снять '
     'вывод целиком')
H2('3.3. Сопоставление процедурной и объектно-ориентированной реализаций')
P('Обе реализации решают одну задачу на одних данных и дают одинаковый '
  'результат. Сопоставление по ключевым критериям приведено в таблице 4.')
TBL('Сопоставление процедурной (Python) и ООП (Java) реализаций',
    ['Критерий', 'Python (процедурная)', 'Java (ООП)'],
    [
        ['Организация кода', 'Функции над словарями и списками',
         'Классы с полями и методами, инкапсуляция'],
        ['Данные', 'Словари из JSON, ключи-строки',
         'Типизированные объекты, связи по ссылкам'],
        ['Правила приёмки', 'Порог хранится в данных этапа',
         'Порог задан наследником Milestone (полиморфизм)'],
        ['Добавление нового типа этапа', 'Правка данных и условий в функциях',
         'Новый наследник Milestone без правки остального кода'],
        ['Проверка типов', 'Динамическая, ошибки видны при прогоне',
         'Статическая, ошибки видны при компиляции'],
        ['Объём кода', 'Меньше (около 150 строк логики)',
         'Больше (около 430 строк с классами), но лучше расширяется'],
    ])
P('Вывод: процедурная версия быстрее пишется и подходит для прототипа и '
  'скриптов, ООП-версия удобнее для роста системы: новые типы этапов и '
  'участников приёмки добавляются без переписывания существующего кода.')
H2('3.4. Состав команды, роли и компетенции (Agile/Scrum)')
P('Для контрактного проекта команда организуется по Scrum: спринты по две '
  'недели, в конце спринта – демо-сборка для издателя и ретроспектива. '
  'Роли и требуемые компетенции приведены в таблице 5.')
TBL('Роли команды проекта по Scrum и требуемые компетенции',
    ['Роль', 'Кто выполняет', 'Требуемые компетенции'],
    [
        ['Product Owner', 'Продюсер студии',
         'Приоритизация backlog, переговоры с издателем, управление бюджетом и сроками'],
        ['Scrum Master', 'Выделенный участник команды',
         'Фасилитация церемоний, снятие блокеров, метрики спринта'],
        ['Development Team: геймплей-программист', 'Разработчик C#/Unity',
         'Unity, C#, ООП, паттерны, Git'],
        ['Development Team: UI/бэкенд-программист', 'Разработчик',
         'UI-фреймворки движка, серверные API, БД'],
        ['Development Team: QA-инженер', 'Тестировщик',
         'Тест-планы, автотесты, баг-трекинг, критерии приёмки'],
        ['Development Team: художник и геймдизайнер', 'Специалисты контента',
         '2D/3D-графика, анимация, баланс, GDD'],
        ['Заказчик (stakeholder)', 'Издатель',
         'Приёмка milestone, финансирование, требования к платформам'],
    ])
H2('3.5. Рынок труда и траектория профессионального роста')
P('По данным Хабр Карьеры за первое полугодие 2026 года медианная зарплата '
  'разработчиков составляет 270 тыс. рублей в Москве, 247 тыс. в '
  'Санкт-Петербурге и 200 тыс. в регионах [13]. Для Unity-разработчика '
  'диапазон зарплат оценивается в 60–320 тыс. рублей, а конкурс на место '
  'достигает 13 человек [14]: рынок предъявляет спрос прежде всего на '
  'уверенных middle-специалистов. Типовые требования вакансий: C# и Unity, '
  'ООП и паттерны, Git и CI/CD, оптимизация производительности, английский '
  'язык для чтения документации и переписки с издателем.')
P('Образовательные программы и курсы, подходящие к теме практики, приведены '
  'в таблице 6.')
TBL('Образовательные программы и курсы повышения квалификации по теме практики',
    ['Уровень', 'Программа', 'Организация', 'Почему подходит'],
    [
        ['Магистратура', '09.04.04 «Архитектура информационных систем», '
         '«Системная инженерия»', 'РТУ МИРЭА, ИИТ [15]',
         'Проектирование ИС и архитектур – прямо продолжает тему практики'],
        ['Аспирантура', '2.3.1 «Системный анализ, управление и обработка '
         'информации, статистика»', 'РТУ МИРЭА [16]',
         'Модели и алгоритмы процессов разработки как объект исследования'],
        ['Повышение квалификации', 'Курс «Unity-разработчик»: базовый уровень',
         'OTUS [17]', 'C# и Unity с нуля до своей игры, практика ревью кода'],
        ['Повышение квалификации', 'Профессия «Разработчик игр на Unity с нуля»',
         'Skillbox [18]', 'Длинная программа с портфолио проектов и трудоустройством'],
    ])
P('Траектория собственного роста: после бакалавриата – позиция junior '
  'Unity-разработчика в контрактной студии, через 2–3 года middle с '
  'ответственностью за свои системы и сборку билдов, далее lead или продюсер '
  'контрактного проекта. Параллельно – магистратура 09.04.04 РТУ МИРЭА и '
  'прокачка английского до уровня переписки с издателем; курсы OTUS/Skillbox '
  'используются для закрытия пробелов по движку и оптимизации.')

# ============================== 4 ==============================
H1('4. ПРОЕКТНЫЙ ЭТАП И ТЕСТИРОВАНИЕ')
H2('4.1. Физическая модель данных средствами PostgreSQL')
P('Физическая модель реализована в PostgreSQL 18 скриптом sql/01_schema.sql: '
  'шесть таблиц логической модели с первичными и внешними ключами, '
  'CHECK-ограничениями на типы этапов, статусы и диапазоны порогов, '
  'составным первичным ключом таблицы build_criterion и индексами по внешним '
  'ключам. Демонстрационные данные загружаются скриптом sql/02_data.sql и '
  'совпадают с данными Python- и Java-версий. Скрипты выполнены в DBeaver; '
  'схема БД, построенная DBeaver по таблицам, приведена на рисунке 9.')
SHOT('Схема БД milestone_acceptance в DBeaver (ERD)',
     'выполнить 01_schema.sql и 02_data.sql, открыть вкладку ERD схемы '
     'milestone_acceptance и снять диаграмму целиком')
P('Аналитические запросы (sql/03_queries.sql) проверяют те же операции, что и '
  'программные версии. Расчётная дата в запросах – 13.12.2026. Документация '
  'СУБД – [19].')
P('Запрос 1 считает прогресс каждого milestone по последней сборке (рисунок '
  '10): ожидается Alpha 80,0%, Beta 100,0%, Gold 83,3%.')
SHOT('Результат запроса 1 (прогресс milestone)',
     'выполнить запрос 1 и снять таблицу результата с колонками met, total, '
     'progress_pct, threshold_pct')
P('Запрос 2 выбирает сборки, готовые к приёмке: порог достигнут и все '
  'обязательные критерии выполнены (рисунок 11): ожидаются сборки 0.1 и 0.6.')
SHOT('Результат запроса 2 (сборки, готовые к приёмке)',
     'выполнить запрос 2 и снять таблицу результата (две строки: 0.1 и 0.6)')
P('Запрос 3 находит просроченные milestone на расчётную дату (рисунок 12): '
  'ожидается Gold со сроком 10.12.2026.')
SHOT('Результат запроса 3 (просроченные milestone)',
     'выполнить запрос 3 и снять таблицу результата (строка Gold)')
P('Запрос 4 выводит журнал решений издателя о приёмке (рисунок 13): четыре '
  'решения с датами и комментариями, включая два отказа.')
SHOT('Результат запроса 4 (журнал решений издателя)',
     'выполнить запрос 4 и снять таблицу результата (четыре строки)')
P('Результаты запросов (рисунки 10–13) совпадают с выводами Python- и '
  'Java-версий, что подтверждает согласованность трёх реализаций. '
  'Листинги SQL – в приложении В.')
H2('4.2. Тестовые сценарии и результаты прогонов')
P('Тесты оформлены модулем unittest (python/tests/test_tracker.py, 11 тестов) '
  'и покрывают операции из таблицы 2, включая граничные случаи. Сценарии '
  'приведены в таблице 7.')
TBL('Тестовые сценарии',
    ['№', 'Сценарий', 'Ожидаемый результат', 'Статус'],
    [
        ['1', 'Прогресс Alpha по сборке 0.1 (4 критерия из 5)', '80,0%', 'пройден'],
        ['2', 'Прогресс Beta по последней сборке 0.6', '100,0%', 'пройден'],
        ['3', 'Milestone без критериев, но со сборкой', 'Прогресс 0, без падения',
         'пройден после исправления'],
        ['4', 'Приёмка сборки 0.1 (Alpha)', 'Принята, причин нет', 'пройден'],
        ['5', 'Приёмка сборки 0.5 (Beta, 66,7%)', 'Отклонена, причина «ниже порога»', 'пройден'],
        ['6', 'Приёмка сборки 0.6 (Beta, все критерии)', 'Принята', 'пройден'],
        ['7', 'Приёмка сборки 0.9 (Gold, обязательный критерий не выполнен)',
         'Отклонена, причина по обязательным критериям', 'пройден'],
        ['8', 'Статусы этапов по решениям', 'Alpha и Beta приняты, Gold на доработке', 'пройден'],
        ['9', 'Просрочка на 13.12.2026', 'Только Gold', 'пройден'],
        ['10', 'Milestone со сроком сегодня', 'Не считается просроченным',
         'пройден после исправления'],
        ['11', 'Отчёт для издателя', 'Содержит проект и просроченный Gold', 'пройден'],
    ])
P('Первый прогон тестов выявил две ошибки (рисунок 14): падение с '
  'ZeroDivisionError на milestone без критериев и ложную просрочку этапа в '
  'день его срока. После исправления (раздел 4.3) все 11 тестов проходят '
  '(рисунок 15).')
SHOT('Прогон тестов до исправления ошибок',
     'переключиться на коммит до фикса (или воспроизвести старый код) и снять '
     'вывод unittest с двумя проблемами; проще: снять сохранённый лог '
     'docs/test_logs/run1_before_fix.txt, открытый в терминале командой type')
SHOT('Прогон тестов после исправления ошибок',
     'выполнить python -m unittest discover -s python/tests -v и снять вывод '
     'с итогом Ran 11 tests ... OK')
H2('4.3. Выявление и устранение ошибок')
P('Обе ошибки найдены тестами и исправлены в отдельном коммите. Описание '
  'приведено в таблице 8.')
TBL('Выявленные и устранённые ошибки',
    ['Ошибка', 'Проявление', 'Причина', 'Исправление', 'Проверка'],
    [
        ['Деление на ноль', 'ZeroDivisionError в milestone_progress',
         'Деление на число критериев без проверки пустого списка',
         'Возврат 0,0 при пустом списке критериев',
         'Тест 3 таблицы 7'],
        ['Ложная просрочка', 'Этап со сроком сегодня попадал в просроченные',
         'Сравнение срока с датой через <= вместо <',
         'Строгое сравнение due_date < today',
         'Тест 10 таблицы 7'],
    ])
H2('4.4. Оценка качества программного кода')
P('Статический анализ Python-кода выполнен Pylint: оценка 8.56/10, все '
  'замечания относятся к стилю (отсутствующие docstrings у части функций, '
  'рекомендация f-строк, финальный перевод строки); ошибок и предупреждений '
  'анализатор не выявил. Java-код компилируется без ошибок и предупреждений '
  'по существу (только служебное сообщение об устаревании цели release 8). '
  'Метрики проекта приведены в таблице 9.')
TBL('Метрики качества и объёма кода',
    ['Показатель', 'Значение'],
    [
        ['Строк кода Python (tracker.py + main.py)', 'LOC_PY'],
        ['Строк кода Java (все файлы пакета tracker)', 'LOC_JAVA'],
        ['Тестов unittest / из них проходят', '11 / 11'],
        ['Оценка Pylint (python/tracker.py, python/main.py)', '8.56/10, только стилевые замечания'],
        ['Ошибок компиляции Java', '0'],
        ['Функций Python, покрытых тестами', '7 из 7'],
    ])
H2('4.5. Организация хранения кода, данных и документации')
P('Проект хранится в Git-репозитории на GitHub: '
  'https://github.com/lipse21/education-practice. Базовый коммит '
  'отчёта: BASE_HASH. Структура репозитория приведена в таблице 10, история '
  'коммитов – на рисунке 16, вид репозитория на GitHub – на рисунке 17. '
  'Коммиты осмысленные и повторяют ход работ: данные, процедурная реализация, '
  'тесты, исправление ошибок, ООП-версия, SQL и диаграммы.')
TBL('Структура репозитория проекта',
    ['Путь', 'Содержимое'],
    [
        ['data/sample_data.json', 'Демонстрационные данные: проект, этапы, критерии, сборки'],
        ['python/', 'Процедурная реализация и демо-сценарий'],
        ['python/tests/', 'Тесты unittest'],
        ['java/src/tracker/', 'ООП-реализация на Java'],
        ['sql/', 'Схема БД, данные, аналитические запросы'],
        ['docs/figures/', 'Диаграммы отчёта (BPMN, ER, блок-схемы, UML)'],
        ['docs/test_logs/', 'Логи прогонов тестов и анализатора'],
        ['README.md', 'Описание проекта и команды запуска'],
    ])
SHOT('История коммитов репозитория на GitHub',
     'запушить репозиторий и снять страницу Commits со списком коммитов и датами')
SHOT('Структура репозитория на GitHub',
     'снять главную страницу репозитория с деревом каталогов и README')
H2('4.6. Описание предлагаемого проектного решения')
P('Предлагается система учёта milestone-сборок и приёмки игры внешним '
  'издателем. Система хранит проекты, milestone-планы с критериями приёмки, '
  'сборки и результаты их проверки, решения издателя; считает прогресс этапов, '
  'определяет готовность сборок к сдаче по порогам Alpha/Beta/Gold и '
  'обязательным критериям, контролирует сроки и формирует отчёт для издателя. '
  'Решение реализовано в трёх согласованных видах: процедурном (Python), '
  'объектно-ориентированном (Java) и в виде физической модели данных '
  'PostgreSQL с аналитическими запросами. Система закрывает рутинные операции '
  'контрактного бизнес-процесса и делает приёмку прозрачной для обеих сторон.')

# ============================== финал ==============================
H1('ЗАКЛЮЧЕНИЕ')
P('В ходе учебной практики выполнены все этапы задания по теме «Разработка '
  'игр по заказу внешнего издателя». На исследовательском этапе освоены среда '
  'разработки и Git, описан бизнес-процесс контрактной студии и его история в '
  'РФ с опорой на датированные источники 2023–2026 годов, выполнен перевод '
  'профессионального источника; по замечаниям руководителя уточнён порядок '
  'приёмки milestone-сборок с входными и выходными документами и обновлён '
  'список источников.')
P('На аналитическом этапе построена BPMN-модель приёмки сборок, выделены '
  'автоматизируемые операции, разработаны логическая модель данных и три '
  'алгоритма с блок-схемами и оценкой сложности, выполнена процедурная '
  'реализация на Python. На организационном этапе спроектированы классы и '
  'иерархии, выполнена ООП-реализация на Java, эквивалентная процедурной, '
  'описаны роли команды по Scrum и траектория профессионального роста с '
  'анализом рынка труда и образовательных программ.')
P('На проектном этапе построена физическая модель данных в PostgreSQL, '
  'составлены и выполнены тестовые сценарии, найдены и исправлены две ошибки, '
  'дана оценка качества кода, организовано хранение кода, данных и '
  'документации в Git-репозитории с историей коммитов.')
P('Ограничения работы: данные демонстрационные, реального издателя и игрового '
  'билда в проекте нет; система покрывает учёт и приёмку, но не саму '
  'разработку игры. Развитие решения: веб-интерфейс для продюсера и издателя, '
  'подключение CI/CD для автоматической регистрации сборок, уведомления о '
  'сроках milestone.')
H1('ГЛОССАРИЙ ОСНОВНЫХ ТЕРМИНОВ')
P('Термины с переводом и пояснениями приведены в таблице 11.')
TBL('Глоссарий основных терминов (английский / русский)',
    ['Термин (EN)', 'Перевод (RU)', 'Пояснение'],
    [
        ['Work for hire', 'Контрактная разработка', 'Модель, при которой студия делает проект по заказу внешней компании за фиксированную плату'],
        ['Publisher', 'Издатель', 'Заказчик игры: финансирует, принимает сборки, выпускает игру'],
        ['Milestone', 'Контрольная точка плана', 'Этап работ (Alpha, Beta, Gold) с критериями и сроком приёмки'],
        ['Build', 'Сборка', 'Версия игры, передаваемая издателю на приёмку'],
        ['Acceptance criteria', 'Критерии приёмки', 'Условия контракта, по которым издатель принимает сборку'],
        ['Vertical slice', 'Вертикальный срез', 'Прототип, показывающий все ключевые системы игры в малом объёме'],
        ['Gold master', 'Финальная сборка', 'Сборка, готовая к тиражированию и релизу'],
        ['Rev share (revenue share)', 'Доля от выручки', 'Модель оплаты процентом от дохода проекта'],
        ['Greenlight', 'Зелёный свет', 'Одобрение запуска проекта в производство'],
        ['Game Design Document (GDD)', 'Дизайн-документ игры', 'Документ с концепцией и требованиями к игре'],
        ['Product Owner', 'Владелец продукта', 'Роль Scrum: приоритеты backlog и ценность продукта'],
        ['Sprint', 'Спринт', 'Короткая итерация разработки с демо и ретроспективой'],
    ])
H1('СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ')
SOURCES = [
    'Федеральный закон от 29.12.2012 № 273-ФЗ «Об образовании в Российской Федерации» (ред. 2024 г.) // Собрание законодательства РФ.',
    'ГОСТ Р 56939-2024. Защита информации. Разработка безопасного программного обеспечения. – М.: Росстандарт, 2024.',
    'ISO/IEC 12207:2017. Systems and software engineering — Software life cycle processes. – Geneva: ISO, 2017.',
    'Савкин, А. И. Специфика российского рынка игровой индустрии: состояние, тенденции и вызовы / А. И. Савкин // Вестник науки. – 2026. – URL: https://cyberleninka.ru/article/n/spetsifika-rossiyskogo-rynka-igrovoy-industrii-sostoyanie-tendentsii-i-vyzovy (дата обращения: 13.12.2026).',
    'Компьютерные и видеоигры (российский рынок) // TAdviser. – Обновлено 01.10.2026. – URL: https://www.tadviser.ru/index.php/Статья:Компьютерные_и_видеоигры_(российский_рынок) (дата обращения: 13.12.2026).',
    'Российский gamedev-рынок вырос на 32% в 2024 году // Smart Ranking. – 26.06.2025. – URL: https://smartranking.ru/ru/analytics/gametech/rossijskij-gamedev-rynok-vyros-na-32-v-2024-godu/ (дата обращения: 13.12.2026).',
    'Исследование: в 2025 году объем игрового рынка России составит 200 млрд рублей, треть придется на Москву // App2Top. – 27.10.2025. – URL: https://app2top.ru/news/issledovanie-v-2025-godu-ob-em-igrovogo-ry-nka-rossii-sostavit-200-mlrd-rublej-tret-pridetsya-na-moskvu-235322.html (дата обращения: 13.12.2026).',
    'Как в России получить деньги на разработку игры в 2026 году // Хабр (блог ggsel). – 20.09.2025. – URL: https://habr.com/ru/companies/ggsel/articles/948736/ (дата обращения: 13.12.2026).',
    'Рынок гейминга и киберспорта в России: white paper / АРИР. – Октябрь 2025. – URL: https://interactivead.ru/wp-content/uploads/2025/10/arir-white-paper-gamingdigital-entertainment-ads_vertikal.pdf (дата обращения: 13.12.2026).',
    'Portnow, J. Opinion: How To Tackle Work For Hire / J. Portnow // Game Developer. – 25.06.2009. – URL: https://www.gamedeveloper.com/game-platforms/opinion-how-to-tackle-work-for-hire (дата обращения: 13.12.2026). – Источник перевода раздела 1.4.',
    'Official Unity Documentation [Электронный ресурс]. – URL: https://docs.unity3d.com/ (дата обращения: 13.12.2026).',
    'Git LFS Documentation [Электронный ресурс]. – URL: https://git-lfs.github.com/ (дата обращения: 13.12.2026).',
    'Зарплаты IT-специалистов в первой половине 2026 года // Хабр Карьера. – 21.07.2026. – URL: https://habr.com/ru/specials/1060148/ (дата обращения: 13.12.2026).',
    'Профессия Unity-разработчик: чем занимается, зарплата и как им стать // Хабр Карьера. – URL: https://career.habr.com/professions/unity-razrabotchik (дата обращения: 13.12.2026).',
    '09.04.04 Программная инженерия – Магистратура // РТУ МИРЭА. – URL: https://www.mirea.ru/education/the-institutes-and-faculties/institut-informatsionnykh-tekhnologiy/training-programs/magistratura/09-04-04-software-engineering/ (дата обращения: 13.12.2026).',
    '2.3. Информационные технологии и телекоммуникации – Аспирантура // РТУ МИРЭА. – URL: https://www.mirea.ru/graduate-students/the-graduate-program/2-3-informatsionnye-tekhnologii-i-telekommunikatsii/ (дата обращения: 13.12.2026).',
    'Курс «Unity-разработчик»: базовый уровень // OTUS. – URL: https://otus.ru/lessons/unity-basic/ (дата обращения: 13.12.2026).',
    'Профессия «Разработчик игр на Unity с нуля» // Skillbox. – URL: https://skillbox.ru/course/profession-unity-middle/ (дата обращения: 13.12.2026).',
    'PostgreSQL 18 Documentation [Электронный ресурс]. – URL: https://www.postgresql.org/docs/18/ (дата обращения: 13.12.2026).',
]
for i, s in enumerate(SOURCES, 1):
    p = P('%d. %s' % (i, s))
    p.paragraph_format.first_line_indent = Cm(0)

PAGEBREAK()
H1('ПРИЛОЖЕНИЕ А')
P('Листинг процедурной реализации на Python', bold=True, center=True, indent=False)
CODEFILE(os.path.join(BASE, 'python', 'tracker.py'), 'python/tracker.py')
CODEFILE(os.path.join(BASE, 'python', 'main.py'), 'python/main.py')
CODEFILE(os.path.join(BASE, 'python', 'tests', 'test_tracker.py'),
         'python/tests/test_tracker.py')
PAGEBREAK()
H1('ПРИЛОЖЕНИЕ Б')
P('Листинги объектно-ориентированной реализации на Java', bold=True, center=True, indent=False)
jdir = os.path.join(BASE, 'java', 'src', 'tracker')
for fn in sorted(os.listdir(jdir)):
    if fn.endswith('.java'):
        CODEFILE(os.path.join(jdir, fn), 'java/src/tracker/' + fn)
PAGEBREAK()
H1('ПРИЛОЖЕНИЕ В')
P('Листинги SQL-скриптов физической модели данных', bold=True, center=True, indent=False)
for fn in ('01_schema.sql', '02_data.sql', '03_queries.sql'):
    CODEFILE(os.path.join(BASE, 'sql', fn), 'sql/' + fn)

# --- метрики и хеш ---
def loc(paths):
    n = 0
    for p in paths:
        with open(p, encoding='utf-8') as f:
            n += len([l for l in f.read().splitlines() if l.strip()])
    return n


loc_py = loc([os.path.join(BASE, 'python', 'tracker.py'),
              os.path.join(BASE, 'python', 'main.py')])
loc_java = loc([os.path.join(jdir, f) for f in os.listdir(jdir) if f.endswith('.java')])
base_hash = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=BASE,
                           capture_output=True, text=True).stdout.strip()
for t in doc.tables:
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                for r in p.runs:
                    if r.text == 'LOC_PY':
                        r.text = str(loc_py)
                    elif r.text == 'LOC_JAVA':
                        r.text = str(loc_java)
for p in doc.paragraphs:
    for r in p.runs:
        if 'BASE_HASH' in r.text:
            r.text = r.text.replace('BASE_HASH', base_hash)

doc.save(OUT)
print('saved', OUT)
print('figures:', fig_no, 'tables:', tbl_no, 'loc_py:', loc_py, 'loc_java:', loc_java)
print('base hash:', base_hash)
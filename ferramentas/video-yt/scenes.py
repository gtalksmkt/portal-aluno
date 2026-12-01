"""Roteiro de gravação: cada cena = URL inicial + script JS (usa window.REC).
Tempos no script são em "tempo de vídeo" (o gravador desacelera tudo e o vídeo final acelera de volta)."""
D = (1440, 900, 2)     # computador (viewport útil ~1440x813)
M = (390, 844, 3)      # celular
DW = {'size': D, 'maxw': 2100, 'maxh': 1200}
MW = {'size': M, 'mobile': True, 'maxw': 860, 'maxh': 1860}

TAB = "[...document.querySelectorAll('[data-tour=c-tabs] button')].find(b=>b.textContent.trim()===%r)"

def tab(t):
    return f"await R.click({TAB % t}, null, 800); await R.wait(900);"

SCENES = {
    'home': {**DW, 'url': '?view=home', 'settle': 0.4, 'script': r"""
        await R.wait(1600);
        await R.moveXY(700, 520, 900);
        await R.scrollTo(250, 1500);
        await R.wait(900);
        await R.move('[data-tour=matriculas] .rail > div', null, 700);
        await R.wait(2600);
        await R.moveXY(1100, 420, 700);
        await R.wait(1200);
        await R.scrollTo(700, 1600);
        await R.wait(1200);
    """},

    'search': {**DW, 'url': '?view=home', 'preset': {'hidePush': True}, 'script': r"""
        await R.wait(500);
        await R.click('[data-tour=search] button', null, 900);
        await R.wait(400);
        await R.type('[data-tour=search] input', 'via aérea', 9);
        await R.wait(700);
        await R.move('[role=listbox] button', null, 700);
        await R.wait(500);
        await R.move([...document.querySelectorAll('[role=listbox] button')][2] || '[role=listbox] button', null, 500);
        await R.wait(1100);
    """},

    'course': {**DW, 'url': '?view=course&course=prep-teme', 'preset': {'hidePush': True}, 'script': r"""
        await R.wait(900);
        await R.move('[data-tour=c-progress]', null, 900);
        await R.wait(700);
        await R.move('[data-tour=c-continue]', null, 800);
        await R.wait(700);
        await R.scrollTo(560, 1800);
        await R.wait(500);
        await R.move('main button', 'Organização de Agenda', 800);
        await R.wait(700);
        await R.scrollTo(980, 1500);
        await R.wait(900);
        await R.scrollTo(0, 1400);
        await R.move('[data-tour=c-tabs] button', 'Material de apoio', 900);
        await R.wait(600);
    """},

    'lesson': {**DW, 'url': '?view=lesson&course=prep-teme', 'preset': {'hidePush': True}, 'script': r"""
        await R.wait(700);
        await R.click('[aria-label=Reproduzir]', null, 900);
        await R.wait(1800);
        await R.click('[data-tour=l-note]', null, 900);
        await R.wait(500);
        await R.type('#note-dock-text', 'Revisar: sequência rápida de intubação', 13);
        await R.wait(400);
        R.key('#note-dock-text', 'Enter');
        await R.wait(1300);
        await R.moveXY(560, 520, 700);
        await R.wait(800);
        await R.scrollTo(520, 1500);
        await R.wait(1300);
    """},

    'quiz': {**DW, 'url': '?view=course&course=prep-teme', 'preset': {'hidePush': True}, 'script': r"""
        await R.wait(500);
        """ + tab('Banco de Questões e Simulados') + r"""
        await R.wait(400);
        await R.click('main button', 'TEME 2023', 900);
        await R.wait(900);
        await R.click('main button', 'Modo estudo', 800);
        await R.wait(500);
        await R.click('main button', 'Iniciar prova', 800);
        await R.wait(1200);
        await R.scrollTo(260, 1200);
        await R.click([...document.querySelectorAll('[data-tour=r-opts] button')][3], null, 900);
        await R.wait(500);
        await R.click('button', 'Confirmar resposta', 800);
        await R.wait(1600);
        await R.scrollBy(380, 1500);
        await R.wait(1400);
    """},

    'result': {**DW, 'url': '?shot=1&view=quiz&course=prep-teme&qphase=result', 'preset': {'hidePush': True}, 'script': r"""
        await R.wait(1600);
        await R.move('[data-tour=s-score]', null, 900);
        await R.wait(900);
        await R.scrollToEl('[data-tour=s-temas]', null, 120, 1600);
        await R.wait(1200);
        await R.scrollToEl('[data-tour=s-map]', null, 120, 1400);
        await R.wait(1300);
    """},

    'builder': {**DW, 'url': '?view=course&course=prep-teme', 'preset': {'hidePush': True}, 'script': r"""
        await R.wait(400);
        """ + tab('Banco de Questões e Simulados') + r"""
        await R.click('main button', 'Montar meu quiz', 900);
        await R.wait(800);
        await R.click('[aria-controls=qb-temas]', null, 800);
        await R.wait(500);
        const boxes = [...document.querySelectorAll('#qb-temas label, #qb-temas button')];
        if (boxes[0]) await R.click(boxes[0], null, 600);
        if (boxes[2]) await R.click(boxes[2], null, 500);
        if (boxes[4]) await R.click(boxes[4], null, 500);
        await R.wait(500);
        await R.click('button', 'Concluir', 700);
        await R.wait(500);
        await R.click('button', '1h', 800);
        await R.wait(1200);
    """},

    'flash': {**DW, 'url': '?view=course&course=prep-teme', 'preset': {'hidePush': True}, 'script': r"""
        await R.wait(400);
        """ + tab('Flashcards') + r"""
        await R.move('[data-tour=f-stats]', null, 800);
        await R.wait(600);
        await R.click('main button', 'Iniciar revisão', 800);
        await R.wait(1200);
        await R.click('main button', 'Mostrar resposta', 900);
        await R.wait(1500);
        await R.click('main button', 'Acertei', 800);
        await R.wait(500);
        await R.click('main button', 'Fácil', 700);
        await R.wait(1400);
    """},

    'desempenho': {**DW, 'url': '?view=course&course=prep-teme', 'preset': {'hidePush': True}, 'script': r"""
        await R.wait(400);
        """ + tab('Meu desempenho') + r"""
        await R.wait(800);
        await R.scrollTo(420, 1700);
        await R.wait(900);
        await R.moveXY(900, 500, 800);
        await R.scrollTo(900, 1600);
        await R.wait(1300);
    """},

    'material': {**DW, 'url': '?view=course&course=prep-teme', 'preset': {'hidePush': True}, 'script': r"""
        await R.wait(400);
        """ + tab('Material de apoio') + r"""
        await R.wait(600);
        await R.click('main button[aria-label^="Baixar"]', null, 900);
        await R.wait(1700);
        await R.scrollBy(300, 1200);
        await R.wait(900);
    """},

    'agenda': {**DW, 'url': '?view=agenda', 'preset': {'hidePush': True}, 'script': r"""
        await R.wait(900);
        await R.move('[data-tour=a-cal]', null, 900);
        await R.wait(500);
        const days = [...document.querySelectorAll('[data-tour=a-cal] button')].filter(b => /^\d+/.test(b.textContent.trim()));
        if (days[17]) await R.click(days[17], null, 800);
        await R.wait(900);
        await R.scrollBy(320, 1400);
        await R.wait(1300);
    """},

    'lives': {**DW, 'url': '?view=live', 'preset': {'hidePush': True}, 'script': r"""
        await R.wait(900);
        await R.move('[data-tour=lv-next]', null, 900);
        await R.wait(700);
        await R.scrollBy(450, 1700);
        await R.wait(900);
    """},

    'podcast': {**DW, 'url': '?view=podcast', 'preset': {'hidePush': True}, 'script': r"""
        await R.wait(900);
        await R.move('[data-tour=pc-list] button', null, 900);
        await R.wait(600);
        await R.scrollBy(400, 1600);
        await R.wait(800);
    """},

    'certs': {**DW, 'url': '?view=certs', 'preset': {'hidePush': True}, 'script': r"""
        await R.wait(900);
        await R.move('[data-tour=ce-stats]', null, 900);
        await R.wait(600);
        await R.scrollToEl('[data-tour=ce-done]', null, 140, 1700);
        await R.wait(1100);
    """},

    'theme': {**DW, 'url': '?view=home', 'preset': {'hidePush': True}, 'script': r"""
        await R.wait(500);
        await R.scrollTo(220, 900);
        await R.click('[data-tour=theme]', null, 1000);
        await R.wait(1600);
        await R.moveXY(700, 500, 900);
        await R.scrollTo(650, 1600);
        await R.wait(900);
    """},

    'tour': {**DW, 'url': '?view=home', 'preset': {'hidePush': True, 'showTourBtn': True}, 'script': r"""
        await R.wait(500);
        await R.click('.tour-btn', null, 1000);
        await R.wait(1300);
        await R.click('button', 'Começar o tour', 800);
        await R.wait(1700);
        await R.click('button', 'Próximo', 800);
        await R.wait(1800);
    """},

    'mobile': {**MW, 'url': '?view=home', 'preset': {'hidePush': True, 'touch': True, 'cx': 300, 'cy': 600}, 'script': r"""
        await R.wait(900);
        await R.moveXY(250, 560, 700);
        await R.scrollTo(380, 1500);
        await R.wait(600);
        await R.railTo('[data-tour=matriculas] .rail', 520, 1300);
        await R.wait(500);
        await R.scrollTo(900, 1500);
        await R.wait(500);
        await R.click('.bottom-nav button', 'Mais', 900);
        await R.wait(1600);
    """},

    'mobile_lesson': {**MW, 'url': '?view=lesson&course=prep-teme', 'preset': {'hidePush': True, 'touch': True, 'cx': 300, 'cy': 600}, 'script': r"""
        await R.wait(800);
        await R.click('[aria-label=Reproduzir]', null, 800);
        await R.wait(1600);
        await R.scrollTo(300, 1400);
        await R.wait(900);
        await R.scrollTo(800, 1600);
        await R.wait(900);
    """},
}

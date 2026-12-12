#!/usr/bin/env python3
"""Final commercial policy: retail prices, panel packages and panel-first CTAs.

Run through integrate-recording-panel.py after the historical generators.
Package markup is removed before retail normalization and rebuilt from current rates.
"""
import json
import re
from pathlib import Path
import runpy

voice_catalog = runpy.run_path(str(Path(__file__).with_name('panel_voices.py')))['voice_catalog']

REGISTER = 'https://vozes.alocucao.com.br/painel/cadastro'
LOGIN = 'https://vozes.alocucao.com.br/painel/'
WA = 'https://wa.me/5527996529832'
OFF_ROUTES = {'locucao-off', 'off-comercial', 'locucao-ia', 'locucao-para-video-institucional', 'espera-telefonica-ura', 'locucao-voz-infantil', 'locucao-campanha-politica'}
GENERAL = {'', 'precos', 'servicos', 'gravacao-off-e-producao', 'planos-para-agencias-revenda', 'vozes', 'locutores'}
PLANS = [('off', 'Voz Off', 10), ('producao', 'Produção com trilha e mixagem', 20)]
PACKAGES = 'Confira os pacotes com desconto no Painel de Gravação.'
LANDINGS = {
    'spot-comercial': ('Spot comercial com Voz IA em até 10 minutos | A Locução',
        'Spot comercial com Voz IA, trilha e mixagem por R$ 20,00. Meta de entrega em até 10 minutos pelo Painel 24h. WhatsApp em horário comercial.'),
    'locucao-off': ('Locução Off com Voz IA em até 5 minutos | A Locução',
        'Voz Off por R$ 10,00, sem trilha ou efeitos. Com Voz IA, a meta de entrega é em até 5 minutos pelo Painel 24h. WhatsApp em horário comercial.'),
    'vozes': ('Banco de vozes | Ouça e escolha no Painel | A Locução',
        'Ouça as vozes no Painel 24h. Com Voz IA, Off em até 5 minutos por R$ 10,00 ou Produção em até 10 minutos por R$ 20,00. WhatsApp em horário comercial.')
}


def channels(prefix='commercial'):
    classes = 'rp-actions rp-hero-actions' if prefix == 'hero' else 'rp-actions'
    return f'<div class="{classes}"><a class="rp-button rp-primary" href="{REGISTER}" data-cta="{prefix}_register">Criar conta grátis</a><a class="rp-button rp-secondary" href="{LOGIN}" data-cta="{prefix}_login">Pedir pelo Painel 24h</a><a class="rp-button rp-secondary" href="{WA}" data-cta="{prefix}_whatsapp">WhatsApp em horário comercial</a></div>'


def packages(route):
    selected = PLANS if route in GENERAL or route.startswith('produtora-de-audio-') else [PLANS[0] if route in OFF_ROUTES else PLANS[1]]
    cards = ''.join(f'<article class="cp-card" data-package="{key}-1"><h3>{name}</h3>'
                    f'<p class="cp-unit"><strong>R$ {price},00</strong> por crédito de até 40 segundos</p>'
                    f'<a class="rp-button rp-primary" href="{LOGIN}" data-cta="package_{key}_1">Pedir pelo Painel 24h</a></article>'
                    for key, name, price in selected)
    return ('<!-- commercial-packages:start --><section class="cp-section" id="pacotes" data-credit-packages>'
            '<div class="rp-shell"><h2>Créditos avulsos e pacotes</h2>'
            f'<div class="cp-grid">{cards}</div><p class="cp-note"><a href="{LOGIN}" data-cta="panel_packages">{PACKAGES}</a></p>'
            '</div></section><!-- commercial-packages:end -->')


def support_links(text):
    def label(m):
        tag, content = m.groups()
        action = re.search(r'data-cta="([^"]+)"', tag)
        if action and 'wa.me/' in tag:
            cta = action[1]
            if cta in {'footer_register','calculator_login','process_register','panel_register'} or cta.endswith('_cadastro') and cta!='rodape_cadastro':
                return re.sub(r'href="[^"]*"', f'href="{REGISTER}"', tag) + 'Criar conta grátis</a>'
            if cta.endswith('_vozes'):
                dest = '#banco-de-vozes' if cta.startswith('regional_') else '/vozes/'
                return re.sub(r'href="[^"]*"', f'href="{dest}"', tag) + 'Ouvir vozes disponíveis</a>'
            if cta in {'footer_login','tutorial_panel','calculator_online','panel_login','blog_final_whatsapp'} or cta.endswith(('_painel','_mobile')):
                tag = tag.replace('blog_final_whatsapp','blog_final_panel')
                return re.sub(r'href="[^"]*"', f'href="{LOGIN}"', tag) + 'Pedir pelo Painel 24h</a>'
        if 'wa.me/' not in tag:
            return m[0]
        tag = re.sub(r'aria-label="[^"]*"', 'aria-label="WhatsApp em horário comercial"', tag)
        if '<svg' in content:
            content = re.sub(r'</svg>.*', '</svg><span>WhatsApp em horário comercial</span>', content, flags=re.S)
            return tag + content + '</a>'
        if 'horário comercial' in content:return m[0]
        if content in {'Solicitar orçamento pelo WhatsApp','Faça seu pedido pelo WhatsApp','Fazer pedido pelo WhatsApp','Atendimento pelo WhatsApp'}:
            content = 'WhatsApp'
        if content == 'Atendimento': content = 'WhatsApp'
        return tag + content.rstrip('.') + ' em horário comercial</a>'
    return re.sub(r'(<a\b[^>]*>)(.*?)</a>', label, text, flags=re.S)


def retail(text):
    for old, new in [('8,50','10,00'), ('11,90','10,00'), ('12,00','10,00'), ('15,00','10,00'),
                     ('19,00','20,00'), ('25,00','20,00'), ('29,90','20,00'), ('30,00','20,00')]:
        text = text.replace('R$ '+old, 'R$ '+new).replace('R%24%20'+old.replace(',', '%2C'), 'R%24%20'+new.replace(',', '%2C'))
    text = re.sub(r'R\$ (12|30)(?![\d,])', lambda m:'R$ 10,00' if m[1]=='12' else 'R$ 20,00',text)
    text = text.replace('a partir de R$ 10,00','R$ 10,00').replace('a partir de R$ 20,00','R$ 20,00')
    text = text.replace('Para dúvidas e pacotes, fale pelo WhatsApp.', PACKAGES)
    text = text.replace('Existem pacotes para compras em quantidade.', PACKAGES)
    text = text.replace('preço único', 'preço avulso').replace('Preço único', 'Preço avulso')
    return re.sub(r"\n(?:[ \t]*\n)+", "\n", text)


def metadata(text, route):
    if route not in LANDINGS:
        return text
    title, desc = LANDINGS[route]
    text = re.sub(r'<title>.*?</title>', '<title>'+title+'</title>', text, count=1, flags=re.S)
    for key, value in [('(?:og|twitter):title', title), ('(?:(?:og|twitter):)?description', desc)]:
        text = re.sub(r'(<meta[^>]*(?:name|property)="'+key+r'"[^>]*content=")[^"]*', lambda m:m[1]+value, text)
    return text

def update(text, route, commercial):
    text = metadata(retail(text), route)
    # Keep schema price types scoped; the free calculator is not a paid service.
    def schema(match):
        obj = json.loads(match[2])
        def walk(o):
            if isinstance(o, dict):
                if o.get('@type') == 'WebApplication' and route == 'calculadora':
                    o['offers'] = {'@type':'Offer', 'price':'0', 'priceCurrency':'BRL'}
                elif o.get('@type') in ('WebPage','CollectionPage','Service','Product') and route in LANDINGS:
                    title, desc = LANDINGS[route]
                    if 'description' in o: o['description'] = desc
                    if o.get('@type') in ('WebPage','CollectionPage'): o['name'] = title
                for key in ('price','lowPrice','highPrice'):
                    price = str(o.get(key,'')).removesuffix('.00')
                    if price in {'8.50','11.90','12','15'}: o[key] = '10.00'
                    if price in {'19','25','29.90','30'}: o[key] = '20.00'
                for v in o.values(): walk(v)
            elif isinstance(o,list):
                for v in o: walk(v)
        walk(obj)
        return match[1]+json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+match[3]
    text = re.sub(r'(<script[^>]*type="application/ld\+json"[^>]*>)(.*?)(</script>)',schema,text,flags=re.S)
    if route not in commercial or 'http-equiv="refresh"' in text:
        return re.sub(r"\n(?:[ \t]*\n)+", "\n", text)
    if '/assets/credit-packages.css' not in text:
        text = text.replace('</head>','<link rel="stylesheet" href="/assets/credit-packages.css?v=20261025">\n</head>',1)
    text = re.sub(r'<div class="rp-actions rp-hero-actions">.*?</div>', lambda _: channels('hero'),text,flags=re.S)
    # Conversion controls go to registration; assistance controls retain WhatsApp.
    def action(m):
        tag, label = m[1], m[2]
        if 'wa.me/' not in tag:
            return m[0]
        if any(x in tag for x in ['single_offer_whatsapp','commercial_mobile','al-cta-primary','btn primary','button primary']):
            tag = re.sub(r'href="[^"]*"',f'href="{REGISTER}"',tag)
            tag = re.sub(r'data-cta="[^"]*"','data-cta="order_register"',tag)
            return tag+'Criar conta grátis</a>'
        if 'floating' in tag:
            tag = re.sub(r'aria-label="[^"]*"','aria-label="WhatsApp em horário comercial"',tag)
            return tag+'WhatsApp em horário comercial</a>'
        return m[0]
    text = re.sub(r'(<a\b[^>]*>)(.*?)</a>',action,text,flags=re.S)
    text = text.replace('Ouça as demonstrações e peça pelo WhatsApp. Nossa equipe ajuda você a escolher a voz e o formato ideal.', 'Ouça as demonstrações e faça seu pedido pelo Painel de Gravação. Conte com nossa equipe pelo WhatsApp para dúvidas e orientação.')
    text = text.replace('Ouça sem cadastro. Peça uma proposta pelo WhatsApp.', 'Ouça sem cadastro. Crie sua conta grátis para fazer seu pedido.')
    text = text.replace('Escolha sua voz e confirme a disponibilidade para gravação rápida pelo WhatsApp.', 'Escolha sua voz, crie sua conta grátis e confira as opções disponíveis no Painel de Gravação.')
    text = text.replace('Solicite seu orçamento pelo WhatsApp, sem cadastro.', 'Cadastre-se gratuitamente para fazer seu pedido no painel. Confira os pacotes com desconto no Painel de Gravação.')
    text = text.replace('Envie seu texto pelo WhatsApp e informe se precisa somente da voz ou do áudio completo. Assim conseguimos orientar o pedido corretamente.', 'Crie sua conta grátis e escolha entre receber somente a voz ou a produção completa. Para orientação e pedidos especiais, fale com nossa equipe pelo WhatsApp.')
    # Preços page did not originally have hero actions.
    if 'data-cta="hero_register"' not in text:
        text = re.sub(r'(<p class="sf-hero-price">.*?</p>)',lambda m:m[0]+channels('hero'),text,count=1,flags=re.S)
    if 'data-cta="hero_register"' not in text:
        text = re.sub(r'(<h1\b[^>]*>.*?</h1>)',lambda m:m[0]+channels('hero'),text,count=1,flags=re.S)
    # A final clear panel CTA supplements any existing specialist content.
    text = re.sub(r'<section class="cp-final".*?</section>','',text,flags=re.S)
    final = '<section class="cp-final"><div class="rp-shell"><h2>Sua próxima gravação começa aqui.</h2><p>Crie sua conta grátis para solicitar seu áudio. Confira os pacotes com desconto no Painel de Gravação.</p>'+channels('final')+'</div></section>'
    text = text.replace('</main>',final+'</main>',1)
    section = packages(route)
    if '<section class="rp-panel"' in text:
        text = text.replace('<section class="rp-panel"',section+'\n<section class="rp-panel"',1)
    else:
        text = text.replace('</main>',section+'</main>',1)
    return re.sub(r"\n(?:[ \t]*\n)+", "\n", text)

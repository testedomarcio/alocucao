"""Public catalog boundary. No public feed or response format has been supplied."""
from html import escape

CATALOG_URL = 'https://painel.alocucao.com.br/vozes'


def read_voices():
    """Return normalized records only once a public read-only source is available."""
    return []


def voice_catalog():
    items = []
    for voice in read_voices():
        name = escape(voice['name'])
        styles = escape(', '.join(voice['styles']))
        audio = voice['sample']
        if audio.startswith('https://'):
            items.append(f'<li>{name} · {escape(voice["type"])} · {styles} '
                         f'<audio controls preload="none" aria-label="Ouvir {name}" src="{escape(audio)}"></audio></li>')
    listing = '<ul>' + ''.join(items) + '</ul>' if items else ''
    return listing + (f'<div class="rp-actions"><a class="rp-button rp-primary" href="{CATALOG_URL}" '
                      'data-cta="panel_voices">Ouvir e escolher as vozes no Painel</a></div>')

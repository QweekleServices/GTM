#!/usr/bin/env python3
"""
Validateur des modules GTM Qweekle.

Usage :  python tools/validate.py
Sortie :  code 0 si tout est valide, 1 sinon.

Verifie :
  1. Les 5 JSON sont valides, et les folders declares sont bien references.
  2. Le module Base ne contient aucun tag de consentement : le consentement
     (defaut et mises a jour) est gere par le modele GTM de la CMP, seul
     capable de poser les etats par defaut a temps.
  3. Les balises d'arrivee (GA4, Google Ads, Meta, TikTok) se declenchent une fois
     par page sur des declencheurs conditionnes a l'etat du consentement
     (modele GTM Consent State), definis a l'identique dans chaque module
     et documentes dans le README.
  4. Les balises Google ont la configuration de cookies attendue.
  5. Garde de deduplication du purchase, par famille de consentement
     (analytics : GA4 ; publicite : Google Ads, Meta, TikTok) : variable et
     declencheur d'exception identiques dans chaque module, balises d'achat
     portant l'exception de leur famille, et balise de memorisation du Base
     qui n'enregistre une famille qu'aux consentements de ses balises.
  6. Google Ads : les balises de conversion et de remarketing recoivent
     l'ID de conversion sans le prefixe AW- (elles l'ajoutent elles-memes).
  7. Meta : [Meta] Initialisation _fbp est la balise de configuration de
     toutes les balises du modele Meta Pixel et teste l'identifiant de la
     boutique ; [Meta] Purchase envoie eventId.
  8. PageView a chaque navigation interne (SPA) : declencheur du Base,
     identique dans Meta et TikTok, utilise par les deux balises SPA, qui
     requierent ad_storage et ad_user_data et n'envoient rien tant que la
     balise de base n'a pas memorise l'URL de son propre PageView.
  9. TikTok : [TikTok] Pixel Base + PageView est la balise de configuration
     des balises d'evenement (le modele echoue sans le code de base).
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODULES = ['qweekle-1-base.json', 'qweekle-2-ga4.json',
           'qweekle-3-meta.json', 'qweekle-4-ads.json',
           'qweekle-5-tiktok.json']

errors, checks = [], 0


def fail(msg):
    errors.append(msg)


def ok(msg):
    global checks
    checks += 1
    print(f'  OK   {msg}')


def container(m):
    return json.loads((ROOT / m).read_text(encoding='utf-8'))['containerVersion']


print('\n== 1. Structure des modules ==')
for m in MODULES:
    try:
        cv = container(m)
    except Exception as exc:
        fail(f'{m} : JSON illisible ({exc})')
        continue
    folders = {f['folderId']: f['name'] for f in cv.get('folder', [])}
    used = {e.get('parentFolderId')
            for k in ('tag', 'trigger', 'variable') for e in cv.get(k, [])}
    orphan = [f'{i} "{n}"' for i, n in folders.items() if i not in used]
    if orphan:
        fail(f'{m} : folder declare mais jamais utilise : {", ".join(orphan)}')
    else:
        ok(f'{m} ({len(cv.get("tag", []))} tags, {len(cv.get("trigger", []))} '
           f'triggers, {len(cv.get("variable", []))} variables)')

print('\n== 2. Consentement gere par la CMP ==')
MEMO_TAG = '[Qweekle] Memorisation purchase'
_base_tags = container('qweekle-1-base.json').get('tag', [])
_consent_tags = [t['name'] for t in _base_tags
                 if 'consent' in t['name'].lower()
                 or "'consent'" in json.dumps(t.get('parameter', []))
                 or '"consent"' in json.dumps(t.get('parameter', []))]
_other_tags = [t['name'] for t in _base_tags if t['name'] != MEMO_TAG]
if _consent_tags:
    fail('module Base : tag(s) de consentement a retirer, le modele GTM de la '
         'CMP pose le consentement : ' + ', '.join(_consent_tags))
elif _other_tags:
    fail('module Base : seule la balise "' + MEMO_TAG + '" est attendue : '
         + ', '.join(_other_tags))
else:
    ok('module Base sans tag de consentement')

print('\n== 3. Balises d arrivee conditionnees au consentement ==')
# Une balise "Une fois par page" bloquee par le consentement est consideree
# comme deja declenchee par GTM : la condition de consentement doit donc etre
# portee par le declencheur (variables GTM Consent State), pas seulement par
# les parametres de consentement de la balise.
ARRIVAL = {
    'Qweekle - CE - Arrivee analytics accorde': ['analytics_storage'],
    'Qweekle - CE - Arrivee publicite accordee': ['ad_storage', 'ad_user_data'],
}
LANDING = {
    'qweekle-2-ga4.json': {
        '[GA4] Configuration': 'Qweekle - CE - Arrivee analytics accorde'},
    'qweekle-3-meta.json': {
        '[Meta] Pixel Base + PageView': 'Qweekle - CE - Arrivee publicite accordee'},
    'qweekle-4-ads.json': {
        '[Google Ads] Configuration': 'Qweekle - CE - Arrivee publicite accordee'},
    'qweekle-5-tiktok.json': {
        '[TikTok] Pixel Base + PageView': 'Qweekle - CE - Arrivee publicite accordee'},
}
CONSENT_TEMPLATE = 'M6BW3'  # GTM Consent State (Ayudante), galerie
readme = (ROOT / 'README.md').read_text(encoding='utf-8')

definitions = {}
for m in MODULES:
    cv = container(m)
    trig = {t['name']: t for t in cv.get('trigger', [])}
    variables = {v['name']: v for v in cv.get('variable', [])}
    templates = {c.get('galleryReference', {}).get('galleryTemplateId')
                 for c in cv.get('customTemplate', [])}
    if m == 'qweekle-1-base.json':
        needed = set(ARRIVAL)
    else:
        needed = set(LANDING.get(m, {}).values())
    for name in sorted(needed):
        t = trig.get(name)
        if t is None:
            fail(f'{m} : declencheur "{name}" absent')
            continue
        definitions.setdefault(name, {})[m] = json.dumps(
            [t.get('customEventFilter'), t.get('filter')], sort_keys=True)
        tested = [p['value'] for f in t.get('filter', [])
                  for p in f['parameter'] if p['key'] == 'arg0']
        for consent_type in ARRIVAL[name]:
            var = f'Qweekle - CONSENT - {consent_type}'
            v = variables.get(var)
            params = {p['key']: p.get('value') for p in (v or {}).get('parameter', [])}
            if v is None or v['type'] != 'cvt_' + CONSENT_TEMPLATE:
                fail(f'{m} : variable "{var}" absente ou pas basee sur GTM Consent State')
            elif params.get('selectTarget') != 'any' or params.get('getType') != consent_type:
                fail(f'{m} : variable "{var}" mal parametree ({params})')
            elif '{{' + var + '}}' not in tested:
                fail(f'{m} : "{name}" ne teste pas {var}')
        if CONSENT_TEMPLATE not in templates:
            fail(f'{m} : modele GTM Consent State (galerie {CONSENT_TEMPLATE}) non embarque')
    for tag_name, trig_name in LANDING.get(m, {}).items():
        tag = next((t for t in cv.get('tag', []) if t['name'] == tag_name), None)
        if tag is None or trig_name not in trig:
            fail(f'{m} : tag {tag_name} ou declencheur {trig_name} introuvable')
            continue
        if tag.get('firingTriggerId') != [trig[trig_name]['triggerId']]:
            fail(f'{m} : {tag_name} doit se declencher uniquement sur "{trig_name}" '
                 '(All Pages le bloquerait definitivement pour un nouveau visiteur)')
        elif tag.get('tagFiringOption') != 'ONCE_PER_LOAD':
            fail(f'{m} : {tag_name} doit etre "Une fois par page" (ONCE_PER_LOAD)')
        else:
            ok(f'{m} : {tag_name} sur "{trig_name}", une fois par page')

for name, per_module in definitions.items():
    if len(set(per_module.values())) > 1:
        fail(f'"{name}" defini differemment selon les modules : {sorted(per_module)}')
        continue
    event_filter = json.loads(next(iter(per_module.values())))[0]
    regex = next((p['value'] for f in event_filter for p in f['parameter']
                  if p['key'] == 'arg1'), '')
    if not all(e in regex for e in ('gtm\\.js', 'cookie_consent_update')):
        fail(f'"{name}" doit ecouter gtm.js et cookie_consent_update')
    elif regex not in readme:
        fail(f'README : expression de "{name}" absente ou differente du JSON ({regex})')
    else:
        ok(f'"{name}" identique dans {len(per_module)} modules et le README')

print('\n== 4. Configuration des cookies des balises Google ==')


def param(tag, key):
    return next((p for p in tag.get('parameter', []) if p['key'] == key), None)


def tag_by_name(m, name):
    return next((t for t in container(m).get('tag', []) if t['name'] == name), None)


for m, name in (('qweekle-2-ga4.json', '[GA4] Configuration'),
                ('qweekle-4-ads.json', '[Google Ads] Configuration')):
    tag = tag_by_name(m, name)
    table = param(tag, 'configSettingsTable') if tag else None
    rows = {e['map'][0]['value']: e['map'][1]['value']
            for e in (table or {}).get('list', [])}
    if rows.get('cookie_domain') != '{{Page Hostname}}':
        fail(f'{m} : {name} doit avoir cookie_domain = {{{{Page Hostname}}}}')
    else:
        ok(f'{m} : {name}, cookie_domain')

_old = [f'{m} : {t["name"]}' for m in MODULES for t in container(m).get('tag', [])
        if t['type'] == 'gclidw']
if _old:
    fail('balise Conversion Linker (type obsolete) a retirer : ' + ', '.join(_old))
else:
    ok('aucune balise Conversion Linker')

print('\n== 5. Garde de deduplication du purchase ==')
# Une garde par famille de consentement : un achat n'est memorise pour une
# famille que si ses balises d'achat ont pu partir. Sinon un achat mesure par
# GA4 seul serait bloque pour la publicite si le visiteur l'accepte ensuite.
GUARD = {
    'analytics': {
        'key': 'qweekle_purchase_ids_analytics',
        'consent': ['analytics_storage'],
        'tags': {'qweekle-2-ga4.json': '[GA4] Evenements Ecommerce'}},
    'publicite': {
        'key': 'qweekle_purchase_ids_ads',
        'consent': ['ad_storage', 'ad_user_data'],
        'tags': {'qweekle-3-meta.json': '[Meta] Purchase',
                 'qweekle-4-ads.json': '[Google Ads] Conversion - Purchase',
                 'qweekle-5-tiktok.json': '[TikTok] CompletePayment'}},
}
OLD_GUARD = {'Qweekle - CJS - Purchase deja envoye', 'Qweekle - CE - purchase deja envoye'}


def guard_var(family):
    return f'Qweekle - CJS - Purchase {family} deja envoye'


def guard_trig(family):
    return f'Qweekle - CE - purchase {family} deja envoye'


def consent_types(tag):
    cs = (tag or {}).get('consentSettings', {})
    if cs.get('consentStatus') != 'NEEDED':
        return None
    return sorted(e['value'] for e in cs.get('consentType', {}).get('list', []))


guard_defs = {}
for m in MODULES:
    cv = container(m)
    variables = {v['name']: v for v in cv.get('variable', [])}
    trig = {t['name']: t for t in cv.get('trigger', [])}
    stale = sorted(OLD_GUARD & (set(variables) | set(trig)))
    if stale:
        fail(f'{m} : ancienne garde commune a retirer : {stale}')
    for family, spec in GUARD.items():
        expected = m == 'qweekle-1-base.json' or m in spec['tags']
        for kind, name, items in (('variable', guard_var(family), variables),
                                  ('trigger', guard_trig(family), trig)):
            if name in items:
                guard_defs.setdefault(name, {})[m] = json.dumps(items[name], sort_keys=True)
            elif expected:
                fail(f'{m} : {kind} "{name}" absent')
        if guard_var(family) in variables:
            code = (param(variables[guard_var(family)], 'javascript') or {}).get('value', '')
            missing = [r for r in re.findall(r'\{\{([^}]+)\}\}', code) if r not in variables]
            if missing:
                fail(f'{m} : variable(s) appelee(s) par "{guard_var(family)}" absente(s) : {missing}')
            if f"'{spec['key']}'" not in code:
                fail(f'{m} : "{guard_var(family)}" doit lire la cle {spec["key"]}')
        if m in spec['tags']:
            tag_name = spec['tags'][m]
            tag = next((t for t in cv.get('tag', []) if t['name'] == tag_name), None)
            if tag is None or guard_trig(family) not in trig:
                fail(f'{m} : {tag_name} ou "{guard_trig(family)}" introuvable')
            elif tag.get('blockingTriggerId') != [trig[guard_trig(family)]['triggerId']]:
                fail(f'{m} : {tag_name} doit avoir l exception "{guard_trig(family)}"')
            elif consent_types(tag) != sorted(spec['consent']):
                fail(f'{m} : {tag_name} doit requerir {spec["consent"]}, comme la memorisation '
                     f'de la famille {family} ({consent_types(tag)})')
            else:
                ok(f'{m} : {tag_name}, exception "{guard_trig(family)}"')

for name, per_module in guard_defs.items():
    if len(set(per_module.values())) > 1:
        fail(f'"{name}" defini differemment selon les modules : {sorted(per_module)}')
    else:
        ok(f'"{name}" identique dans {len(per_module)} modules')

base = container('qweekle-1-base.json')
btrig = {t['name']: t for t in base.get('trigger', [])}
memo = next((t for t in base.get('tag', []) if t['name'] == MEMO_TAG), None)
memo_html = (param(memo, 'html') or {}).get('value', '') if memo else ''
# Chaque famille doit etre memorisee sous sa cle, a la condition de consentement
# de ses balises d'achat (toutes sur la meme ligne du script).
_memo_lines = {family: next((l for l in memo_html.splitlines()
                             if f"remember('{spec['key']}')" in l), '')
               for family, spec in GUARD.items()}
_memo_bad = [family for family, spec in GUARD.items()
             if sorted(re.findall(r'\{\{Qweekle - CONSENT - ([a-z_]+)\}\} === true',
                                  _memo_lines[family])) != sorted(spec['consent'])]
if memo is None:
    fail(f'module Base : balise "{MEMO_TAG}" absente')
elif memo.get('priority', {}).get('value') != '-100':
    fail(f'module Base : "{MEMO_TAG}" doit avoir la priorite -100')
elif memo.get('firingTriggerId') != [btrig.get('Qweekle - CE - purchase', {}).get('triggerId')]:
    fail(f'module Base : "{MEMO_TAG}" doit se declencher sur "Qweekle - CE - purchase"')
elif memo.get('blockingTriggerId'):
    fail(f'module Base : "{MEMO_TAG}" ne doit pas avoir d exception (une famille deja '
         'memorisee ne doit pas empecher de memoriser l autre)')
elif _memo_bad:
    fail(f'module Base : "{MEMO_TAG}" doit memoriser chaque famille aux memes consentements '
         f'que ses balises d achat : {_memo_bad}')
else:
    ok(f'module Base : "{MEMO_TAG}", priorite -100, purchase, une cle par famille de consentement')

ids = {}
for m in MODULES:
    cv = container(m)
    for kind, key in (('tag', 'tagId'), ('trigger', 'triggerId'), ('variable', 'variableId')):
        for e in cv.get(kind, []):
            ids.setdefault((kind, e[key]), set()).add(e['name'])
GUARD_NAMES = {MEMO_TAG} | {f(family) for family in GUARD for f in (guard_var, guard_trig)}
clash = {k: v for k, v in ids.items()
         if len(v) > 1 and any(n in GUARD_NAMES for n in v)}
if clash:
    fail(f'IDs en conflit avec les elements de la garde : {clash}')
else:
    ok('IDs des elements de la garde sans conflit entre modules')

print('\n== 6. Google Ads : ID de conversion sans prefixe ==')
ADS_CONST = '{{Qweekle - CONST - [A CONFIGURER] Google Ads Conversion ID}}'
ADS_CJS = 'Qweekle - CJS - Google Ads Conversion ID sans prefixe'
_direct = [f'{m} : {t["name"]}' for m in MODULES for t in container(m).get('tag', [])
           if t['type'] in ('awct', 'sp') and ADS_CONST in json.dumps(t, ensure_ascii=False)]
if _direct:
    fail('balise(s) awct/sp referencant directement la constante Conversion ID '
         '(prefixe AW- en double) : ' + ', '.join(_direct))
else:
    ok('aucune balise awct/sp ne reference directement la constante Conversion ID')
_ads = container('qweekle-4-ads.json')
for name in ('[Google Ads] Conversion - Purchase', '[Google Ads] Remarketing'):
    tag = tag_by_name('qweekle-4-ads.json', name)
    value = (param(tag, 'conversionId') or {}).get('value') if tag else None
    if value != '{{' + ADS_CJS + '}}':
        fail(f'qweekle-4-ads.json : {name} doit utiliser {{{{{ADS_CJS}}}}} ({value})')
    else:
        ok(f'qweekle-4-ads.json : {name}, Conversion ID sans prefixe')
_cjs = next((v for v in _ads.get('variable', []) if v['name'] == ADS_CJS), None)
if _cjs is None or ADS_CONST not in (param(_cjs, 'javascript') or {}).get('value', ''):
    fail(f'qweekle-4-ads.json : variable "{ADS_CJS}" absente ou ne lisant pas la constante')
else:
    ok(f'qweekle-4-ads.json : variable "{ADS_CJS}"')

print('\n== 7. Meta : initialisation _fbp et identifiant d evenement ==')
META = 'qweekle-3-meta.json'
FBP_TAG = '[Meta] Initialisation _fbp'
META_BASE = '[Meta] Pixel Base + PageView'
# Chaque balise du modele Meta Pixel initialise le pixel a son premier
# declenchement : toutes doivent donc etre precedees de l'initialisation.
META_PIXEL_TAGS = [META_BASE, '[Meta] ViewContent', '[Meta] AddToCart',
                   '[Meta] InitiateCheckout', '[Meta] Purchase']
_fbp = tag_by_name(META, FBP_TAG)
_fbp_html = (param(_fbp, 'html') or {}).get('value', '') if _fbp else ''
if _fbp is None:
    fail(f'{META} : balise "{FBP_TAG}" absente')
else:
    _no_setup = [n for n in META_PIXEL_TAGS
                 if (tag_by_name(META, n) or {}).get('setupTag') != [{'tagName': FBP_TAG}]]
    if _no_setup:
        fail(f'{META} : "{FBP_TAG}" doit etre la balise de configuration de : {_no_setup}')
    else:
        ok(f'{META} : "{FBP_TAG}" balise de configuration des {len(META_PIXEL_TAGS)} balises '
           'du modele Meta Pixel')
    if "'_fbp=fb.' + index + '.'" not in _fbp_html:
        fail(f'{META} : "{FBP_TAG}" doit tester l identifiant de la boutique '
             '(prefixe _fbp=fb.<index>.)')
    else:
        ok(f'{META} : "{FBP_TAG}" teste l identifiant de la boutique')
_purchase = tag_by_name(META, '[Meta] Purchase')
_event_id = (param(_purchase, 'eventId') or {}).get('value') if _purchase else None
if _event_id != '{{Qweekle - DLV - ecommerce.transaction_id}}':
    fail(f'{META} : [Meta] Purchase doit envoyer eventId = transaction_id, pour la '
         f'deduplication avec l API Conversions ({_event_id})')
else:
    ok(f'{META} : [Meta] Purchase, eventId = transaction_id')

print('\n== 8. PageView a chaque navigation interne (SPA) ==')
TIKTOK = 'qweekle-5-tiktok.json'
TIKTOK_BASE = '[TikTok] Pixel Base + PageView'
SPA_TRIG = 'Qweekle - CE - page_view SPA'
SPA_VAR = 'Qweekle - CJS - Navigation SPA'
SPA_TAGS = {META: '[Meta] PageView SPA', TIKTOK: '[TikTok] PageView SPA'}
# Balise qui memorise l'URL du PageView du premier affichage, et variable
# globale partagee avec la balise SPA du meme module.
SPA_MARKER = {META: (FBP_TAG, 'qweekleMetaPageViewUrl'),
              TIKTOK: (TIKTOK_BASE, 'qweekleTikTokPageViewUrl')}
AD_CONSENT = ['ad_storage', 'ad_user_data']
spa_defs = {}
for m in ['qweekle-1-base.json'] + list(SPA_TAGS):
    cv = container(m)
    trig = {t['name']: t for t in cv.get('trigger', [])}
    variables = {v['name']: v for v in cv.get('variable', [])}
    for kind, name, items in (('declencheur', SPA_TRIG, trig),
                              ('variable', SPA_VAR, variables)):
        if name not in items:
            fail(f'{m} : {kind} "{name}" absent')
        else:
            spa_defs.setdefault(name, {})[m] = json.dumps(items[name], sort_keys=True)
    if m in SPA_TAGS:
        tag = next((t for t in cv.get('tag', []) if t['name'] == SPA_TAGS[m]), None)
        if tag is None or SPA_TRIG not in trig:
            fail(f'{m} : {SPA_TAGS[m]} ou "{SPA_TRIG}" introuvable')
        elif tag.get('firingTriggerId') != [trig[SPA_TRIG]['triggerId']]:
            fail(f'{m} : {SPA_TAGS[m]} doit se declencher sur "{SPA_TRIG}"')
        elif consent_types(tag) != AD_CONSENT:
            fail(f'{m} : {SPA_TAGS[m]} doit requerir {AD_CONSENT}, comme les autres balises '
                 f'du module ({consent_types(tag)})')
        else:
            ok(f'{m} : {SPA_TAGS[m]} sur "{SPA_TRIG}", consentement {AD_CONSENT}')
for name, per_module in spa_defs.items():
    if len(set(per_module.values())) > 1:
        fail(f'"{name}" defini differemment selon les modules : {sorted(per_module)}')
    elif 'qweekle-1-base.json' not in per_module:
        fail(f'"{name}" absent du module Base')
    else:
        ok(f'"{name}" identique dans {len(per_module)} modules')


def html_of(m, name):
    tag = tag_by_name(m, name)
    return (param(tag, 'html') or {}).get('value', '') if tag else ''


def consent_ref(consent_type):
    return '{{Qweekle - CONSENT - ' + consent_type + '}}'


for m, name, needed in ((META, FBP_TAG, ['ad_storage']),
                        (META, SPA_TAGS[META], AD_CONSENT),
                        (TIKTOK, SPA_TAGS[TIKTOK], AD_CONSENT)):
    untested = [c for c in needed if consent_ref(c) not in html_of(m, name)]
    if untested:
        fail(f'{m} : {name} doit tester {[consent_ref(c) for c in untested]}')
    else:
        ok(f'{m} : {name} teste {", ".join(needed)}')

# Un seul PageView par page : la balise de base memorise l'URL de son PageView
# et la balise SPA n'envoie rien tant que cette URL n'est pas memorisee. Sans
# cela, les deux partent sur le meme page_view quand la balise de base se
# declenche a partir du 2e page_view (CMP dont l'evenement n'est pas reconnu).
for m, (setter, marker) in SPA_MARKER.items():
    spa_html = html_of(m, SPA_TAGS[m])
    setter_tag = tag_by_name(m, setter) or {}
    if not re.search(r'\b(?:w|window)\.' + marker + r' = ', html_of(m, setter)):
        fail(f'{m} : {setter} doit memoriser l URL de son PageView dans window.{marker}')
    # Une balise de configuration s'execute chaque fois que le declencheur de la
    # balise principale correspond, meme quand celle-ci (une fois par page) ne
    # repart pas : sans ce test, l'URL est reecrite a chaque page_view et la
    # balise SPA n'envoie plus rien (constate en Apercu).
    elif (setter_tag.get('tagFiringOption') != 'ONCE_PER_LOAD'
          and f"typeof window.{marker} !== 'string' &&" not in html_of(m, setter)):
        fail(f'{m} : {setter} repasse a chaque evenement, elle ne doit memoriser '
             f'window.{marker} que la premiere fois')
    elif f"typeof window.{marker} !== 'string'" not in spa_html:
        fail(f'{m} : {SPA_TAGS[m]} ne doit rien envoyer tant que window.{marker} n est pas '
             'renseigne par la balise de base')
    else:
        ok(f'{m} : URL du premier PageView memorisee par {setter}, attendue par {SPA_TAGS[m]}')

print('\n== 9. TikTok : code de base avant les balises d evenement ==')
# Le modele TikTok Pixel echoue ("ttq not found") si le code de base n'est pas
# passe. La balise de base, une fois par page, est donc la balise de
# configuration de chaque balise d'evenement.
_tiktok = container(TIKTOK)
_tpl_types = {'cvt_' + c['galleryReference']['galleryTemplateId']
              for c in _tiktok.get('customTemplate', [])
              if c.get('galleryReference', {}).get('owner') == 'tiktok'}
_events = [t for t in _tiktok.get('tag', []) if t['type'] in _tpl_types]
_no_setup = [t['name'] for t in _events if t.get('setupTag') != [{'tagName': TIKTOK_BASE}]]
if not _events:
    fail(f'{TIKTOK} : aucune balise basee sur le modele TikTok Pixel')
elif _no_setup:
    fail(f'{TIKTOK} : "{TIKTOK_BASE}" doit etre la balise de configuration de : {_no_setup}')
elif (tag_by_name(TIKTOK, TIKTOK_BASE) or {}).get('tagFiringOption') != 'ONCE_PER_LOAD':
    fail(f'{TIKTOK} : "{TIKTOK_BASE}" doit etre "Une fois par page", sinon elle renverrait '
         'une PageView a chaque evenement')
else:
    ok(f'{TIKTOK} : "{TIKTOK_BASE}" balise de configuration des {len(_events)} balises '
       'd evenement')

NEW_ELEMENTS = {SPA_TRIG, SPA_VAR, ADS_CJS, FBP_TAG} | set(SPA_TAGS.values())
clash = {k: v for k, v in ids.items()
         if len(v) > 1 and any(n in NEW_ELEMENTS for n in v)}
if clash:
    fail(f'IDs en conflit avec les elements ajoutes en 1.3.0 : {clash}')
else:
    ok('IDs des elements ajoutes en 1.3.0 sans conflit entre modules')

print('\n' + '=' * 60)
if errors:
    print(f'ECHEC : {len(errors)} probleme(s)\n')
    for e in errors:
        print(f'  - {e}')
    sys.exit(1)
print(f'OK : {checks} verifications passees')

# Référence DataLayer et modules GTM — Qweekle

> **Audience** : agences marketing et intégrateurs techniques
> Document complémentaire à [README.md](README.md)
>
> **Version** : 1.4 — 28/12/2026

Ce document comporte deux parties :
- **Partie 1 — Le dataLayer** : les événements poussés par la plateforme Qweekle, leur structure de données et les valeurs attendues ;
- **Partie 2 — Les modules GTM** : le fonctionnement des modules, la référence de leurs éléments, les tests avancés et le dépannage technique.

L'installation des modules est décrite dans le [README](README.md).

---

## Table des matières

**Partie 1 — Le dataLayer**

1. [Structure générale](#1-structure-générale)
2. [Le champ `affiliation`](#2-le-champ-affiliation)
3. [Objet `ecommerce`](#3-objet-ecommerce)
4. [Structure d'un `item`](#4-structure-dun-item)
5. [Objet `user`](#5-objet-user)
6. [Règles monétaires : `value`, remises, bons cadeaux, acomptes](#6-règles-monétaires--value-remises-bons-cadeaux-acomptes-)
7. [Événement de page : `page_view`](#7-événement-de-page--page_view)
8. [Événements ecommerce](#8-événements-ecommerce)
9. [Événements utilisateur](#9-événements-utilisateur)
10. [Notes d'implémentation](#10-notes-dimplémentation)

**Partie 2 — Les modules GTM**

11. [Consentement et balises d'arrivée](#11-consentement-et-balises-darrivée)
12. [Référence des éléments des modules](#12-référence-des-éléments-des-modules)
13. [Envois côté serveur : déduplication](#13-envois-côté-serveur--déduplication)
14. [Tests avancés](#14-tests-avancés)
15. [Dépannage technique](#15-dépannage-technique)

---

# Partie 1 — Le dataLayer

## 1. Structure générale

Chaque push dans le dataLayer suit la structure GA4 standard :

```javascript
window.dataLayer.push({
  event: 'nom_evenement',
  ecommerce: { ... },   // présent sur les événements ecommerce
  user: { ... },        // présent quand l'utilisateur est identifié
  // champs contextuels selon l'événement
});
```

> **Important** : avant chaque événement ecommerce, Qweekle pousse `{ ecommerce: null }` pour vider l'objet ecommerce précédent et éviter les pollutions de données entre événements.

### Liste des événements

| Événement | Catégorie | Déclencheur |
|---|---|---|
| `page_view` | Navigation | Chaque navigation réelle (SPA) |
| `view_item_list` | Ecommerce | Affichage d'une liste / carrousel de produits |
| `view_item` | Ecommerce | Affichage d'une fiche produit (en navigation interne uniquement pour l'instant, voir [section 8](#view_item--affichage-dune-fiche-produit)) |
| `add_to_cart` | Ecommerce | Ajout au panier (tous les produits de l'action) |
| `remove_from_cart` | Ecommerce | Retrait du panier |
| `view_cart` | Ecommerce | Affichage du panier |
| `begin_checkout` | Ecommerce | Entrée dans le tunnel de commande |
| `add_shipping_info` | Ecommerce | Validation de l'étape réservation (pas de livraison chez Qweekle — l'événement GA4 standard est réutilisé pour cette étape du tunnel) |
| `add_payment_info` | Ecommerce | Validation des informations de paiement |
| `purchase` | Ecommerce | Confirmation de commande (retour du site de paiement), une seule fois par commande |
| `login` | Utilisateur | Connexion |
| `sign_up` | Utilisateur | Création de compte |
| `sign_out` | Utilisateur | Déconnexion |

---

## 2. Le champ `affiliation`

Le champ `affiliation` identifie l'établissement à l'origine de l'événement. Il permet — **c'est optionnel** — de mutualiser un même conteneur GTM (et une même propriété GA4) entre plusieurs établissements : chaque événement reste rattaché à son site via ce champ.

| Règle | Valeur |
|---|---|
| **Contenu** | Slug technique unique et **immuable** de l'établissement |
| **Format** | Code court ASCII MAJUSCULES, séparateur `-`. Ex. `RE-VOL` |
| **Présence** | Dans `ecommerce.affiliation` sur tous les événements ecommerce, et à la racine sur `page_view` |

```javascript
// Événement ecommerce
{ event: 'view_cart', ecommerce: { affiliation: 'RE-VOL', ... } }

// page_view
{ event: 'page_view', affiliation: 'RE-VOL', ... }
```

> ⚠️ Le slug est **figé une fois pour toutes** : c'est la clé de segmentation par site dans GA4. Ce n'est jamais le nom d'affichage du site.

---

## 3. Objet `ecommerce`

### Structure complète

```javascript
ecommerce: {
  currency:       "EUR",           // toujours présent
  affiliation:    "RE-VOL",        // slug du site — toujours présent
  value:          1093,            // valeur monétaire de l'événement, en euros (float)
  transaction_id: "OXXX…",         // purchase uniquement — unique par commande
  coupon:         "PROMO10",       // code de réduction appliqué (optionnel)
  tax:            0,               // purchase — TVA si applicable
  shipping:       0,               // purchase — frais si applicables
  shipping_tier:  "Réservation",   // add_shipping_info uniquement
  payment_type:   "external",      // add_payment_info et purchase
  items: [ /* voir section 4 */ ]
}
```

### Détail des champs

| Champ | Type | Présence | Description |
|---|---|---|---|
| `currency` | string | Tous les événements | Code devise ISO 4217. Valeur fixe : `EUR` |
| `affiliation` | string | Tous les événements | Slug du site (voir [section 2](#2-le-champ-affiliation)) |
| `value` | float | Sauf `view_item_list` | Valeur monétaire de l'événement en euros (voir [section 6](#6-règles-monétaires--value-remises-bons-cadeaux-acomptes-)) |
| `transaction_id` | string | `purchase` | Identifiant unique de la commande |
| `coupon` | string | Optionnel | Code de **réduction** appliqué à la commande (pas les bons cadeaux — voir section 6) |
| `tax` / `shipping` | float | `purchase` | TVA / frais, si applicables |
| `shipping_tier` | string | `add_shipping_info` | Mode retenu à l'étape réservation (ex. `Réservation`) |
| `payment_type` | string | `add_payment_info`, `purchase` | Mode de paiement (ex. `external` = redirection vers le site de paiement) |
| `item_list_id` | string | `view_item_list` | Slug de la liste affichée (kebab-case ASCII) |
| `item_list_name` | string | `view_item_list` | Libellé lisible de la liste |
| `items` | array | Tous les événements | Tableau des produits concernés (voir section 4) |

---

## 4. Structure d'un `item`

```javascript
{
  item_id:        "PXXXa13ee922d27541bab805d442dac91861",
  item_name:      "Journée Magique Illimitée",
  item_brand:     "RÊVOLUTION",          // marque / nom du site — cohérent par site
  item_category:  "Activités",           // LE TAG — contexte d'affichage (voir 4.2)
  item_category2: "Entrées & Accès",     // catégorie catalogue
  item_category3: "Billets Journée",     // sous-catégorie catalogue
  item_category4: "TICKET",              // type de produit
  price:          18,                    // prix unitaire en euros, net de réduction
  quantity:       1,
  index:          2,                     // position dans la liste (événements de liste)
  item_list_id:   "activites",           // liste d'origine (slug)
  item_list_name: "Activités"            // liste d'origine (libellé)
}
```

### 4.1 Détail des champs

| Champ | Type | Présence | Description |
|---|---|---|---|
| `item_id` | string | Toujours | Identifiant unique du produit |
| `item_name` | string | Toujours | Nom du produit |
| `item_brand` | string | Toujours | Marque (nom du site/parc), identique pour tous les produits d'un site |
| `item_category` | string | Toujours | **Le tag** : univers merchandising d'où le produit a été ajouté (voir 4.2) |
| `item_category2` | string | Toujours | Catégorie dans le catalogue produit |
| `item_category3` | string | Toujours | Sous-catégorie dans le catalogue produit |
| `item_category4` | string | Toujours | Type de produit. Valeurs : `TICKET`, `PACK`, `GIFTCARD`, `A` (activité), `S` (souvenir/service) |
| `price` | float | Toujours | Prix unitaire en euros, **net de réduction** (voir section 6) |
| `quantity` | integer | Sauf `view_item_list` | Quantité |
| `discount` | float | Optionnel | Montant remisé **par unité** (en euros, pas un %), si code de réduction |
| `coupon` | string | Optionnel | Code de réduction au niveau item |
| `index` | integer | Événements de liste | Position du produit dans la liste |
| `item_list_id` | string | Voir 4.2 | Slug de la liste d'où le produit a été découvert |
| `item_list_name` | string | Voir 4.2 | Libellé de cette liste, ou `(direct)` |

### 4.2 `item_category` : le tag de parcours ⭐

Les quatre niveaux de catégorie n'ont **pas la même nature** :

- **`item_category2/3/4` = attributs catalogue.** Pour un même `item_id`, ils sont **identiques sur tous les événements et tous les parcours**. Ils décrivent le produit.
- **`item_category` = le tag (attribut de parcours).** Il reflète **le contexte d'affichage d'où le produit a été ajouté au panier** (liste, carrousel, univers du header). Il décrit le parcours, pas le produit.

Règles du tag :

1. **Capture à l'ajout** : la valeur est celle de la liste/carrousel d'où l'utilisateur a ajouté le produit.
2. **Figé par ligne de panier** : la valeur capturée est persistée sur la ligne et rejouée à l'identique sur `view_cart → begin_checkout → add_shipping_info → add_payment_info → purchase`.
3. **`(direct)`** : ajout sans contexte de liste (accès URL directe, ajout depuis la fiche produit, reprise de panier). Dans ce cas `item_list_name` vaut aussi `(direct)` et `item_list_id` est absent.
4. **Deux lignes du même produit peuvent porter deux tags différents** : chaque ligne garde le tag du contexte d'où *elle* a été ajoutée. C'est voulu — cela mesure quel univers de merchandising convertit.

Exemple observé : « Journée Magique Illimitée » ajouté depuis le carrousel *Activités* garde `item_category: "Activités"` jusqu'au bout du tunnel, même lorsqu'il apparaît par ailleurs dans la liste *Billets & Accès* (où le `view_item_list` le montre avec le tag de **cette** liste).

> **Analyse GA4** : utilisez `item_category2/3/4` pour les rapports produit (taxonomie stable), et `item_category` pour analyser la performance des univers de merchandising.

---

## 5. Objet `user`

Présent sur tous les événements quand l'utilisateur est connecté ou identifié.

```javascript
user: {
  user_id:      "CXXXa2296967a1af49cfa3df36ab3d249d1f",
  email_sha256: "dd95e5e0cf238314fd2918b0bc52f17f03e2be22545e8b42da5ac81a9756f041"
}
```

| Champ | Type | Description |
|---|---|---|
| `user_id` | string | Identifiant interne de l'utilisateur dans Qweekle |
| `email_sha256` | string | Hash SHA-256 de l'adresse email (minuscules, sans espaces) |

> Ces champs sont absents si l'utilisateur n'est pas connecté. Les variables GTM retournent `undefined` dans ce cas — aucune donnée utilisateur n'est envoyée aux plateformes.

---

## 6. Règles monétaires : `value`, remises, bons cadeaux, acomptes ⭐

> **Principe fondateur** : la `value` d'un `purchase` représente **la valeur de la commande (le chiffre d'affaires)** — ce que vaut ce qui est vendu — **pas** le montant encaissé en ligne à cet instant.

Chez Qweekle, trois mécanismes réduisent le « montant à payer en ligne » mais ont des sens économiques différents :

| Mécanisme | Nature | Effet sur `value` | Champ |
|---|---|---|---|
| **Code de réduction** (geste commercial) | Vraie remise | **Réduit** `value` | `ecommerce.coupon` (code) + `item.discount` (montant/unité) |
| **Bon cadeau** (avoir prépayé, acheté comme produit `GIFTCARD`) | Moyen de paiement | **N'affecte pas** `value` | `gift_card_amount` (racine, montant utilisé) |
| **Acompte** (paiement partiel en ligne, solde réglé sur place) | Modalité de règlement | **N'affecte pas** `value` | `amount_paid` / `amount_due` (racine) |

Règles :

- `item.price` = prix unitaire **net de réduction** (après `discount`, mais avant bon cadeau/acompte qui ne sont pas des remises).
- `ecommerce.value` = `Σ(price × quantity)` = **valeur de commande**. Identique de `begin_checkout` à `purchase` (panier inchangé). Jamais minorée par un bon cadeau ou un acompte.
- `amount_paid` = montant réellement encaissé en ligne. `amount_due` = solde réglé sur place. `gift_card_amount` = part réglée en bon cadeau.
- Contrôle de cohérence : `amount_paid + amount_due + gift_card_amount = value`.

> Le solde d'un acompte étant réglé **sur place**, GA4 ne le verra jamais autrement : `value` doit porter la commande entière au `purchase`, sinon ce chiffre d'affaires est définitivement perdu.

> **Champ de saisie unique « coupon / bon cadeau »** : l'interface peut proposer un seul champ, mais le dataLayer route selon le type résolu du code — code de réduction → `coupon`/`discount` et `value` minorée ; bon cadeau → `gift_card_amount` et `value` inchangée.

---

## 7. Événement de page : `page_view`

Poussé à chaque navigation réelle (changement de route SPA), avec le contexte de page.

```javascript
{
  event: 'page_view',
  affiliation: 'RE-VOL',
  page_type: 'list',        // home | list | product | account | auth | checkout | confirmation
  page_title: 'RÊVOLUTION - Billets & Accès',
  page_path: '/billets-et-acces',
  user: { user_id: '…', email_sha256: '…' }
}
```

| Champ | Description |
|---|---|
| `affiliation` | Slug du site |
| `page_type` | Type de page — enum fermé : `home`, `list`, `product`, `account`, `auth`, `checkout`, `confirmation` |
| `page_title` / `page_path` | Titre et chemin de la page |

> **`page_view` n'est émis qu'une fois par navigation** : la plateforme ignore deux affichages consécutifs de la même URL. Une redirection interne en émet un par URL traversée : ouvrir `/account` sans être connecté émet `/account`, puis `/auth/login?redirect=…`.

> **Note module GA4** : le module GA4 n'exploite pas cet événement — les pages vues GA4 sont mesurées nativement par la balise Google. Celle-ci se déclenche une fois par page sur le déclencheur `Qweekle - CE - Arrivee analytics accorde` : au chargement si le visiteur a déjà consenti, sinon à l'acceptation des cookies. La mesure améliorée de GA4 suit ensuite les changements de page de la Vente en ligne (SPA). `page_view` reste disponible dans le dataLayer pour les usages avancés (segmentation par `page_type`, autres plateformes), avec une précaution pour toute balise déclenchée sur cet événement : voir [Deux `page_view` vus par GTM](#deux-page_view-vus-par-gtm-à-chaque-navigation-interne).

> **Note modules Meta et TikTok** : le PageView du premier affichage est envoyé par la balise de base du pixel. À partir du 2e `page_view` d'un même chargement (navigation interne), le déclencheur `Qweekle - CE - page_view SPA` envoie un PageView par `[Meta] PageView SPA` et `[TikTok] PageView SPA`.

### Deux `page_view` vus par GTM à chaque navigation interne

La boutique pousse `page_view` **une seule fois** par navigation. GTM en voit pourtant un second, pendant l'événement `gtm.historyChange-v2` : dans Tag Assistant, la condition « `_event` est égal à `page_view` » y est vraie, alors que ce second `page_view` est absent du dataLayer.

**Origine vraisemblable, non prouvée** : la mesure améliorée de GA4, qui émet son propre `page_view` à chaque changement d'URL.

**Aucun envoi en double** (constaté en test) : GA4, Meta et TikTok reçoivent un seul PageView par page. `[Meta] PageView SPA` et `[TikTok] PageView SPA` mémorisent la dernière URL envoyée (`window.qweekleMetaPageViewUrl` et `window.qweekleTikTokPageViewUrl`) et n'envoient rien au second passage. Tag Assistant les compte donc 2 fois par navigation, sans effet sur les données.

À ne pas modifier :
- le contrôle d'URL de ces deux balises : sans lui, chaque navigation interne serait comptée deux fois ;
- dans GA4, l'option de la mesure améliorée qui compte les pages vues d'après l'historique du navigateur : sans elle, la navigation interne ne serait plus mesurée.

> ⚠️ **Balises ajoutées par vos soins** : une balise déclenchée sur `page_view` partirait **2 fois** à chaque navigation interne. Ajoutez-y le même contrôle d'URL, avec un nom de variable qui lui est propre :

```html
<script>
(function () {
  var url = location.pathname + location.search;
  if (window.maBalisePageViewUrl === url) return;  // second passage : ne rien envoyer
  window.maBalisePageViewUrl = url;
  // … votre code de suivi ici
})();
</script>
```

---

## 8. Événements ecommerce

Chaque événement est précédé d'un push `{ ecommerce: null }`. Tous portent `currency`, `affiliation` et `items` ; `user` est présent si l'utilisateur est identifié.

### `view_item_list` — Affichage d'une liste de produits

Déclenché à l'affichage d'une liste ou d'un carrousel. Les items portent `index` et `item_list_id/name` ; `value` et `quantity` sont absents.

```javascript
{
  event: 'view_item_list',
  ecommerce: {
    currency: 'EUR',
    affiliation: 'RE-VOL',
    item_list_id: 'billets-et-acces',
    item_list_name: 'Billets & Accès',
    items: [
      {
        item_id: 'PXXX…', item_name: 'Abonnement Annuel Rêveur', item_brand: 'RÊVOLUTION',
        item_category: 'Billets & Accès',       // tag = la liste affichée
        item_category2: 'Entrées & Accès', item_category3: 'Passes & Abonnements', item_category4: 'TICKET',
        price: 199, index: 1,
        item_list_id: 'billets-et-acces', item_list_name: 'Billets & Accès'
      }
      // … tous les items visibles de la liste
    ]
  },
  user: { … }
}
```

---

### `view_item` — Affichage d'une fiche produit

`value` = prix du produit. L'item porte le `item_list_id/name` de la liste d'origine si le produit a été atteint depuis une liste.

> ⚠️ **`view_item` n'est actuellement poussé qu'en navigation interne**, pas au chargement direct d'une fiche produit (lien partagé, annonce, rechargement). Les balises déclenchées sur `view_item` (`[GA4] Evenements Ecommerce`, `[Meta] ViewContent`, `[TikTok] ViewContent`, `[Google Ads] Remarketing`) ne partent donc pas dans ce cas.

```javascript
{
  event: 'view_item',
  ecommerce: {
    currency: 'EUR',
    affiliation: 'RE-VOL',
    value: 60,
    items: [ /* 1 item : le produit consulté */ ]
  },
  user: { … }
}
```

---

### `add_to_cart` — Ajout au panier

Contient **tous les produits réellement ajoutés par l'action** (un ajout groupé de N produits ⇒ N entrées dans `items[]`), chacun avec sa `quantity`. `value` = `Σ(price × quantity)` des items ajoutés.

Le tag (`item_category`) et la liste d'origine (`item_list_*`) sont **capturés à cet instant** et resteront figés sur la ligne de panier (voir [section 4.2](#42-item_category--le-tag-de-parcours-)). Ajout depuis la fiche produit ou sans contexte de liste ⇒ `item_category: "(direct)"`.

```javascript
{
  event: 'add_to_cart',
  ecommerce: {
    currency: 'EUR',
    affiliation: 'RE-VOL',
    value: 425,
    items: [
      { item_id: 'PXXX…', item_name: 'Forfait Journée accompagnant', /* … */ price: 55, quantity: 3,
        item_list_id: 'explorez-tous-les-mondes', item_list_name: 'Explorez Tous les Mondes' },
      { item_id: 'PXXX…', item_name: 'Journée Découverte Complète', /* … */ price: 65, quantity: 4,
        item_list_id: 'explorez-tous-les-mondes', item_list_name: 'Explorez Tous les Mondes' }
    ]
  },
  user: { … }
}
```

---

### `remove_from_cart` — Suppression du panier

Même structure que `add_to_cart` : les items retirés, avec leur `quantity`. `value` = somme des lignes retirées.

---

### `view_cart` — Affichage du panier

Tous les items du panier, chaque ligne avec son tag figé. `value` = valeur totale du panier.

> Plusieurs lignes avec le même `item_id` sont **normales et voulues** (une ligne par contexte d'ajout) — ne pas agréger par `item_id`.

---

### `begin_checkout` — Entrée dans le tunnel de commande

Tous les items du panier. `value` = valeur de commande — elle reste identique jusqu'au `purchase`.

```javascript
{
  event: 'begin_checkout',
  ecommerce: {
    currency: 'EUR',
    affiliation: 'RE-VOL',
    value: 1093,
    coupon: 'PROMO10',        // si code de réduction appliqué
    items: [ /* tous les items du panier */ ]
  },
  user: { … }
}
```

---

### `add_shipping_info` — Étape réservation

Émis à la validation de l'étape réservation/retrait du tunnel. Structure identique à `begin_checkout`, plus `shipping_tier`.

```javascript
{
  event: 'add_shipping_info',
  ecommerce: {
    currency: 'EUR',
    affiliation: 'RE-VOL',
    value: 1093,
    shipping_tier: 'Réservation',
    items: [ /* tous les items */ ]
  },
  user: { … }
}
```

---

### `add_payment_info` — Validation du paiement

Émis à la validation des informations de paiement, juste avant la redirection vers le site de paiement. Structure identique, plus `payment_type`.

```javascript
{
  event: 'add_payment_info',
  ecommerce: {
    currency: 'EUR',
    affiliation: 'RE-VOL',
    value: 1093,
    payment_type: 'external',
    items: [ /* tous les items */ ]
  },
  user: { … }
}
```

> **Confirmé en conditions réelles** (capture du 18/09/2026, 3 occurrences) : l'événement est bien émis sur le site marchand, **avant** la redirection vers le domaine de paiement. Il porte l'objet `ecommerce` complet (`value`, `items`, `payment_type: "external"`) et, sur les 3 occurrences observées, l'objet `user`. Le site imposant la connexion avant le paiement, le cas non authentifié n'a pas pu être observé — ne pas supposer qu'il est impossible pour autant.
>
> C'est donc la **dernière étape de tunnel mesurable côté marchand** : le domaine de paiement ne charge pas GTM, et plus aucun événement n'est émis entre ce point et le `purchase` au retour. Utile pour mesurer le taux d'abandon au paiement (`add_payment_info` → `purchase`).

---

### `purchase` — Confirmation de commande

L'événement le plus important. Le paiement s'effectue sur un domaine dédié **sans GTM** : le `purchase` est émis **au retour sur le site de vente**, sur la page de confirmation (`page_type: "confirmation"`), après paiement réussi.

```javascript
{
  event: 'purchase',
  ecommerce: {
    currency:       'EUR',
    affiliation:    'RE-VOL',
    transaction_id: 'OXXX…',        // unique par commande
    value:          1093,           // VALEUR DE COMMANDE (CA) — jamais minorée par bon cadeau/acompte
    tax:            0,
    shipping:       0,
    coupon:         'PROMO10',      // si code de réduction
    payment_type:   'external',
    items: [ /* tous les items, tags figés, prix nets */ ]
  },
  amount_paid:      500,            // montant encaissé en ligne (acompte) — racine
  amount_due:       593,            // solde réglé sur place — racine
  gift_card_amount: 0,              // part réglée en bon cadeau — racine
  user: { user_id: '…', email_sha256: '…' }
}
```

Les trois paramètres monétaires complémentaires sont à la **racine** du push (paramètres custom GA4, hors `ecommerce`) — voir [section 6](#6-règles-monétaires--value-remises-bons-cadeaux-acomptes-).

> **Le `purchase` n'est émis qu'une fois par commande et par navigateur.** La page de confirmation mémorise les `transaction_id` déjà envoyés dans le localStorage de la boutique (clé `qw_ga4_purchases_sent`, 50 derniers identifiants) : un rechargement, un retour arrière ou la réouverture d'un lien de paiement qui redirige vers la confirmation n'émet pas de nouveau `purchase`. Voir les limites en [section 10](#10-notes-dimplémentation).

---

## 9. Événements utilisateur

### `login` — Connexion

```javascript
{
  event: 'login',
  user: {
    user_id:      'CXXX…',
    email_sha256: 'dd95e5e0…'
  }
}
```

### `sign_up` — Inscription

```javascript
{
  event: 'sign_up',
  user: {
    user_id:      'CXXX…',
    email_sha256: 'dd95e5e0…'
  }
}
```

### `sign_out` — Déconnexion

```javascript
{
  event: 'sign_out',
  affiliation: 'FU-N',
  user: {
    user_id:      'CXXX…',        // dernier utilisateur connu
    email_sha256: 'dd95e5e0…'
  }
}
```

> L'objet `user` porte encore l'utilisateur **qui vient de se déconnecter**. Ne pas s'en servir pour alimenter un `user_id` après cet événement.

> ⚠️ **Aucun module Qweekle ne consomme `sign_out`** : contrairement à `login` et `sign_up`, il n'existe ni déclencheur ni balise pour cet événement dans les modules livrés. L'événement est bien poussé par la plateforme, mais rien ne le transmet à GA4. Pour le mesurer, créer un déclencheur Custom Event `sign_out` et une balise GA4 sur le modèle de `[GA4] login`.

> `login` et `sign_up` portent aussi `method` (`"email"`) et `affiliation` à la racine.

---

## 10. Notes d'implémentation

**Site de paiement** : le tunnel redirige vers le domaine de paiement `payments.qweekle.app`, qui **ne charge pas GTM**. Aucun événement n'est émis pendant le paiement ; la conversion remonte via le `purchase` au retour sur la page de confirmation du site de vente. Ce domaine doit être déclaré dans GA4, parmi les **référents indésirables** du flux de données : sinon GA4 ouvre une nouvelle session au retour du paiement et attribue chaque `purchase` à `payments.qweekle.app / referral` (voir [README, section 3.2](README.md#32-ga4)). Il n'a en revanche pas à être déclaré pour Google Ads : le clic publicitaire est mémorisé sur la boutique et s'y trouve toujours au retour du paiement (voir [README, section 5.1](README.md#51-google-ads--annonces-vers-un-site-vitrine)).

**Déduplication** : chaque `purchase` contient un `transaction_id` unique. Ce champ sert d'`order_id`/`event_id` pour la déduplication entre le Pixel Meta navigateur et l'API Conversions Meta côté serveur, entre le pixel TikTok et l'API Événements TikTok, et pour la déduplication des conversions Google Ads. Ne jamais réutiliser un même `transaction_id`.

**Émission unique du `purchase`** : la plateforme n'émet le `purchase` qu'une fois par commande (voir [`purchase`](#purchase--confirmation-de-commande)). Aucun garde n'est nécessaire dans GTM. Deux limites :
- la mémorisation est propre à **un navigateur** : une confirmation rouverte depuis un autre appareil, un autre navigateur ou après effacement des données du site émet un nouveau `purchase`, avec le même `transaction_id`. GA4 ne déduplique cet identifiant que pour un même utilisateur ;
- elle ne dépend pas du **consentement** : un `purchase` émis avant que le visiteur accepte les cookies n'est pas réémis après son accord.

**Valeurs monétaires** : toutes les valeurs sont en euros, en float (ex : `52.99`). Jamais en centimes.

**Données utilisateur** : `email_sha256` est calculé côté serveur par Qweekle (SHA-256 de l'email en minuscules, sans espaces). Compatible avec Meta Advanced Matching, TikTok Advanced Matching et Google Enhanced Conversions.

**Conteneur mutualisé (optionnel)** : un même conteneur GTM peut être partagé entre plusieurs établissements ; la ségrégation se fait alors par `affiliation`. Dans cette configuration, toute analyse dans GA4 doit filtrer ou segmenter sur ce champ.

---

# Partie 2 — Les modules GTM

## 11. Consentement et balises d'arrivée

Le consentement est géré par le modèle GTM de la CMP, installé selon le [README](README.md#31-bandeau-cookies--obligatoire-pour-tous). Ce modèle pose le consentement par défaut avant tout autre événement, puis le met à jour selon le choix du visiteur. Les modules Qweekle ne contiennent aucune balise de consentement : ils lisent simplement cet état.

**Implémentation basique** : les modules appliquent le Consent Mode en implémentation **basique**. Aucune balise Google n'est chargée et aucune donnée n'est envoyée avant l'acceptation des cookies. Tag Assistant (« A consent management platform (CMP) may be blocking tags ») et GTM (« Taux de consentement de 0 % ») affichent alors des alertes, qui sont attendues. Celle de GTM est calculée sur les jours précédents : elle peut persister quelques jours après une modification.

> ⚠️ **Limite connue** : si le visiteur change de page avant de répondre au bandeau, le `gclid` présent dans l'URL d'arrivée n'est plus disponible au moment du consentement, et la conversion Google Ads n'est pas attribuée.

> ⚠️ Un modèle réglé par défaut sur « accordé » laisse partir les balises avant le choix du visiteur. Seul le modèle de la CMP, sur « Initialisation du consentement », pose le consentement par défaut à temps : une balise en HTML personnalisé n'est traitée qu'après le chargement du conteneur. Une CMP sans modèle GTM compatible Consent Mode v2 ne convient donc pas.

### Relance des balises après consentement

Un nouveau visiteur n'a pas encore donné son accord quand la page se charge : les balises d'arrivée (`[GA4] Configuration`, `[Google Ads] Configuration`, `[Meta] Pixel Base + PageView`, `[TikTok] Pixel Base + PageView`) sont alors bloquées. La Vente en ligne ne rechargeant pas la page à chaque clic, elles ne repartiraient qu'au retour du paiement, sans les paramètres de campagne de l'URL d'arrivée (`gclid`, `utm_*`, `fbclid`, `ttclid`).

Les balises d'arrivée ne se déclenchent donc pas sur « All Pages », mais sur deux déclencheurs qui vérifient l'état du consentement à chaque événement :

| Déclencheur | Condition | Balises |
|---|---|---|
| `Qweekle - CE - Arrivee analytics accorde` | `analytics_storage` accordé | `[GA4] Configuration` |
| `Qweekle - CE - Arrivee publicite accordee` | `ad_storage` et `ad_user_data` accordés | `[Google Ads] Configuration`, `[Meta] Pixel Base + PageView`, `[TikTok] Pixel Base + PageView` |

Chaque balise part **une seule fois par page** : dès le chargement pour un visiteur qui a déjà consenti, au moment de l'acceptation pour un nouveau visiteur, et jamais pour un visiteur qui refuse.

L'état du consentement est lu par les variables `Qweekle - CONSENT - …`, basées sur le modèle de la galerie **GTM Consent State** (Ayudante), importé avec les modules. La condition est portée par les déclencheurs eux-mêmes : dans GTM, une balise « Une fois par page » bloquée par le consentement est considérée comme déjà déclenchée, et ne repartirait pas à l'acceptation.

Les deux déclencheurs écoutent :

| Événement | Poussé par |
|---|---|
| `gtm.js` | GTM, au chargement du conteneur (visiteur ayant déjà consenti) |
| `cookie_consent_update` | Templates GTM Cookiebot et CookieYes |
| `axeptio_update` | Axeptio |
| `didomi-consent` | Didomi |
| `page_view` | Qweekle, à chaque changement de page. Filet de sécurité : la balise part alors à la page suivante, sans les paramètres de campagne |

Si votre CMP pousse un autre événement lors de la mise à jour du consentement, repérez son nom dans l'onglet **Data Layer** du mode Aperçu, puis ajoutez-le à l'expression régulière des deux déclencheurs `Qweekle - CE - Arrivee …` (GTM → **Déclencheurs**).

---

## 12. Référence des éléments des modules

Les noms des éléments indiquent leur nature :

| Préfixe | Nature |
|---|---|
| `DLV` | Variable qui lit une valeur du dataLayer |
| `CONST` | Constante, renseignée une fois par client |
| `CJS` | Variable Custom JavaScript, qui transforme ou combine des données |
| `CONSENT` | Variable qui lit l'état d'un type de consentement |
| `CE` | Déclencheur sur un événement personnalisé (Custom Event) |

Tous les éléments sont préconfigurés, hormis les constantes `[A CONFIGURER]`. Hors des dossiers `Qweekle` et `Qweekle - [A CONFIGURER]`, l'import ajoute les modèles de la galerie (Meta Pixel, TikTok Pixel, GTM Consent State) et les variables intégrées, que GTM ne permet pas de ranger dans un dossier.

### 12.1 Module Base

#### Variables DataLayer — `Qweekle - DLV -`

Ces variables lisent directement les clés poussées par Qweekle dans le `dataLayer`. Elles sont utilisées par tous les autres modules.

| Variable | Clé dataLayer lue | Valeur par défaut | Description |
|---|---|---|---|
| `Qweekle - DLV - ecommerce` | `ecommerce` | — | Objet ecommerce complet du dernier événement |
| `Qweekle - DLV - ecommerce.items` | `ecommerce.items` | — | Tableau des produits de l'événement |
| `Qweekle - DLV - ecommerce.value` | `ecommerce.value` | — | Valeur de commande (en euros) — jamais minorée par un bon cadeau ou un acompte |
| `Qweekle - DLV - ecommerce.currency` | `ecommerce.currency` | `EUR` | Code devise ISO |
| `Qweekle - DLV - ecommerce.affiliation` | `ecommerce.affiliation` | — | Slug de l'établissement (utile si un conteneur est mutualisé entre plusieurs établissements) |
| `Qweekle - DLV - ecommerce.transaction_id` | `ecommerce.transaction_id` | — | Identifiant unique de commande |
| `Qweekle - DLV - ecommerce.coupon` | `ecommerce.coupon` | — | Code de réduction éventuel appliqué |
| `Qweekle - DLV - ecommerce.payment_type` | `ecommerce.payment_type` | — | Mode de paiement (ex. `external`) |
| `Qweekle - DLV - ecommerce.shipping_tier` | `ecommerce.shipping_tier` | — | Mode retenu à l'étape réservation |
| `Qweekle - DLV - user.user_id` | `user.user_id` | — | ID de l'utilisateur connecté |
| `Qweekle - DLV - user.email_sha256` | `user.email_sha256` | — | Hash SHA-256 de l'email de l'utilisateur |
| `Qweekle - DLV - amount_paid` | `amount_paid` | — | Montant encaissé en ligne (acompte), sur `purchase` |
| `Qweekle - DLV - amount_due` | `amount_due` | — | Solde réglé sur place, sur `purchase` |
| `Qweekle - DLV - gift_card_amount` | `gift_card_amount` | — | Part réglée en bon cadeau, sur `purchase` |

#### Triggers — `Qweekle - CE -`

| Trigger | Type | Événement écouté |
|---|---|---|
| `Qweekle - CE - view_item_list` | Custom Event | `view_item_list` |
| `Qweekle - CE - view_item` | Custom Event | `view_item` |
| `Qweekle - CE - add_to_cart` | Custom Event | `add_to_cart` |
| `Qweekle - CE - remove_from_cart` | Custom Event | `remove_from_cart` |
| `Qweekle - CE - view_cart` | Custom Event | `view_cart` |
| `Qweekle - CE - begin_checkout` | Custom Event | `begin_checkout` |
| `Qweekle - CE - add_shipping_info` | Custom Event | `add_shipping_info` |
| `Qweekle - CE - add_payment_info` | Custom Event | `add_payment_info` |
| `Qweekle - CE - purchase` | Custom Event | `purchase` |
| `Qweekle - CE - login` | Custom Event | `login` |
| `Qweekle - CE - sign_up` | Custom Event | `sign_up` |
| `Qweekle - CE - Tous les evenements ecommerce` | Custom Event (regex) | Tous les événements ecommerce en une seule règle |
| `Qweekle - CE - Arrivee analytics accorde` | Custom Event (regex) + condition | Chargement, mise à jour du consentement ou `page_view`, si `analytics_storage` est accordé (voir [section 11](#relance-des-balises-après-consentement)) |
| `Qweekle - CE - Arrivee publicite accordee` | Custom Event (regex) + condition | Mêmes événements, si `ad_storage` et `ad_user_data` sont accordés |
| `Qweekle - CE - page_view SPA` | Custom Event + condition | `page_view`, si `Qweekle - CJS - Navigation SPA` vaut `true` (navigation interne). Utilisé par les balises PageView SPA de Meta et TikTok |

Le trigger regex écoute le pattern :
```
^(view_item_list|view_item|add_to_cart|remove_from_cart|view_cart|begin_checkout|add_shipping_info|add_payment_info|purchase)$
```

Les deux triggers d'arrivée écoutent le pattern :
```
^(gtm\.js|cookie_consent_update|axeptio_update|didomi-consent|page_view)$
```

#### Variables de consentement — `Qweekle - CONSENT -`

Basées sur le modèle de la galerie **GTM Consent State** (Ayudante), elles renvoient `true` si le type de consentement est accordé au moment de l'événement.

| Variable | Type de consentement lu |
|---|---|
| `Qweekle - CONSENT - analytics_storage` | `analytics_storage` |
| `Qweekle - CONSENT - ad_storage` | `ad_storage` |
| `Qweekle - CONSENT - ad_user_data` | `ad_user_data` |

#### Variables Custom JavaScript

**`Qweekle - CJS - Navigation SPA`** — Renvoie `true` à partir du 2e `page_view` du dataLayer dans un même chargement, c'est-à-dire lors d'une navigation interne de la boutique. Le premier affichage est couvert par les balises de base Meta et TikTok.

---

### 12.2 Module GA4

#### Paramètres de consentement

Tous les tags de ce module requièrent `analytics_storage`. Ce paramètre est déjà configuré dans les fichiers importés — aucune action manuelle n'est nécessaire.

#### Variable Constante

| Variable | Valeur par défaut | Description |
|---|---|---|
| `Qweekle - CONST - [A CONFIGURER] GA4 Measurement ID` | `G-XXXXXXXXXX` | Identifiant de la propriété GA4 du client |

#### Variable Custom JavaScript

**`Qweekle - CJS - GA4 User ID`**
Retourne le `user.user_id` depuis le dataLayer, ou `undefined` si l'utilisateur n'est pas connecté. Utilisé dans les user properties GA4.

#### Tags

**`[GA4] Configuration`**
- Type : Balise Google (`googtag`)
- Déclenchement : `Qweekle - CE - Arrivee analytics accorde`, une fois par page
- Consentement requis : `analytics_storage`
- Paramètre `tagId` : `{{Qweekle - CONST - [A CONFIGURER] GA4 Measurement ID}}`
- Envoie le `user_id` si l'utilisateur est connecté

**`[GA4] Evenements Ecommerce`**
- Type : Événement GA4 (`gaawe`)
- Déclenchement : `Qweekle - CE - Tous les evenements ecommerce`
- Consentement requis : `analytics_storage`
- L'objet `ecommerce` est lu depuis le dataLayer : `affiliation`, `value`, `items`, `transaction_id`, `coupon`, `payment_type`, `shipping_tier` sont transmis automatiquement à GA4
- Envoie 3 paramètres custom sur `purchase` : `amount_paid`, `amount_due`, `gift_card_amount` (absents des autres événements — voir [section 6](#6-règles-monétaires--value-remises-bons-cadeaux-acomptes-))

> 💡 Pour exploiter `amount_paid`, `amount_due` et `gift_card_amount` dans les rapports, créez les définitions personnalisées correspondantes dans GA4 (Admin → Définitions personnalisées → Métriques personnalisées, portée Événement, unité Devise).

**`[GA4] login`** — Déclenchement : `Qweekle - CE - login` · Envoie le `user_id` en user property

**`[GA4] sign_up`** — Déclenchement : `Qweekle - CE - sign_up` · Envoie le `user_id` en user property

---

### 12.3 Module Meta

> Ce module inclut le modèle officiel **Meta Pixel** de la galerie (éditeur : Meta). Il sera disponible dans GTM → Modèles après l'import. Il est fourni tel que Meta le publie, avec l'option **« Meta-enabled Conversions API integration »** cochée : ne modifiez pas le modèle.

> 💡 L'option « Meta-enabled Conversions API integration » n'a d'effet utile qu'avec une intégration côté serveur (API Conversions), absente chez la plupart des clients.

#### Paramètres de consentement

Tous les tags basés sur le modèle Meta Pixel, ainsi que `[Meta] PageView SPA`, requièrent `ad_storage` et `ad_user_data`. Ces paramètres sont déjà configurés dans les fichiers importés — aucune action manuelle n'est nécessaire.

`[Meta] Initialisation _fbp` n'a ni déclencheur ni paramètre de consentement : elle ne s'exécute que comme balise de configuration des balises du modèle Meta Pixel, et son script vérifie lui-même `Qweekle - CONSENT - ad_storage`.

#### Advanced Matching

L'Advanced Matching est activé sur tous les tags Meta. L'email hashé (`user.email_sha256`) et le user ID (`user.user_id`) sont envoyés automatiquement sur chaque événement quand ils sont présents dans le dataLayer.

#### Variable Constante

| Variable | Valeur par défaut | Description |
|---|---|---|
| `Qweekle - CONST - [A CONFIGURER] Meta Pixel ID` | `000000000000000` | Identifiant du Pixel Meta du client |

#### Variables Custom JavaScript

**`Qweekle - CJS - Navigation SPA`** — Identique à celle du module Base, embarquée avec le déclencheur `Qweekle - CE - page_view SPA`.

**`Qweekle - CJS - Meta Event Props`** — Construit l'objet propriétés pour ViewContent, AddToCart, InitiateCheckout (`content_ids`, `contents`, `content_type`, `value`, `currency`). Ajoute `content_category` depuis `item_category2` (catégorie catalogue, stable) du premier produit si disponible.

**`Qweekle - CJS - Meta Purchase Props`** — Identique, avec `order_id` en plus et `content_category` depuis `item_category2` du premier produit.

#### Tags

Tous les tags basés sur le modèle Meta Pixel partagent : `disablePushState: true`, `advancedMatching: true`, consentement `ad_storage` + `ad_user_data`, et la balise de configuration `[Meta] Initialisation _fbp`.

| Tag | Déclencheur | Événement Meta |
|---|---|---|
| `[Meta] Pixel Base + PageView` | `Qweekle - CE - Arrivee publicite accordee` (une fois par page) | `PageView` du premier affichage |
| `[Meta] Initialisation _fbp` | Aucun : s'exécute chaque fois que le déclencheur d'une balise basée sur le modèle Meta Pixel correspond | — |
| `[Meta] PageView SPA` | `Qweekle - CE - page_view SPA` | `PageView` de chaque navigation interne |
| `[Meta] ViewContent` | `Qweekle - CE - view_item` | `ViewContent` |
| `[Meta] AddToCart` | `Qweekle - CE - add_to_cart` | `AddToCart` |
| `[Meta] InitiateCheckout` | `Qweekle - CE - begin_checkout` | `InitiateCheckout` |
| `[Meta] Purchase` | `Qweekle - CE - purchase` | `Purchase`, avec `eventID` = `transaction_id` |

**`[Meta] Initialisation _fbp`** — HTML personnalisé. Initialise l'identifiant navigateur Meta (`_fbp`) de la boutique avant le chargement du pixel. Balise de configuration de toutes les balises basées sur le modèle Meta Pixel, la première qui se déclenche étant celle qui charge le pixel. Ne fait rien sans consentement publicitaire, ni si l'identifiant de la boutique existe déjà. Avant `[Meta] Pixel Base + PageView`, elle mémorise aussi l'URL du `PageView` envoyé, pour `[Meta] PageView SPA`, une seule fois par page.

> 💡 Dans le mode Aperçu, cette balise apparaît déclenchée plusieurs fois par page : GTM exécute une balise de configuration chaque fois que le déclencheur de la balise principale correspond, même quand celle-ci, réglée sur « Une fois par page », ne repart pas. Le déclencheur de `[Meta] Pixel Base + PageView` correspond à chaque `page_view`. C'est attendu : le script ne refait rien les fois suivantes.

**`[Meta] PageView SPA`** — HTML personnalisé (`fbq('track', 'PageView')`). Le `PageView` est ainsi envoyé au premier affichage par `[Meta] Pixel Base + PageView`, puis à chaque navigation interne par cette balise. Elle requiert `ad_storage` et `ad_user_data`, vérifie la présence du pixel, et n'envoie qu'un `PageView` par URL. Elle n'envoie rien tant que le `PageView` du premier affichage n'est pas parti : si les deux balises se déclenchent sur le même `page_view`, un seul `PageView` est envoyé.

---

### 12.4 Module Google Ads

#### Paramètres de consentement

| Tag | Consentement requis |
|---|---|
| `[Google Ads] Configuration` | `ad_storage`, `ad_user_data` |
| `[Google Ads] Conversion - Purchase` | `ad_storage`, `ad_user_data` |
| `[Google Ads] Remarketing` | `ad_storage`, `ad_user_data` |

Ces paramètres sont déjà configurés dans les fichiers importés — aucune action manuelle n'est nécessaire.

#### Cross-domain

Le module ne contient pas de balise Conversion Linker : `[Google Ads] Configuration` mémorise le clic sur la boutique. Si vos annonces mènent à un site vitrine, la liaison entre domaines se configure dans Google Ads (voir [README, section 5.1](README.md#51-google-ads--annonces-vers-un-site-vitrine)).

#### Variables Constantes

| Variable | Valeur par défaut | Description |
|---|---|---|
| `Qweekle - CONST - [A CONFIGURER] Google Ads Conversion ID` | `AW-XXXXXXXXXX` | Identifiant du compte Google Ads du client, saisi **avec** le préfixe `AW-` |
| `Qweekle - CONST - [A CONFIGURER] Google Ads Conversion Label` | `XXXXXXXXXXXXXXXXXXX` | Libellé de la conversion Purchase |

#### Variables Custom JavaScript

**`Qweekle - CJS - User Data (Enhanced Conversions)`** — Construit l'objet `{ sha256_email_address, external_id }` pour les Enhanced Conversions. Retourne `undefined` si ni l'email ni le user_id ne sont disponibles.

**`Qweekle - CJS - Google Ads Conversion ID sans prefixe`** — Renvoie la constante Conversion ID sans le préfixe `AW-`. Utilisée par `[Google Ads] Conversion - Purchase` et `[Google Ads] Remarketing`, qui ajoutent elles-mêmes le préfixe : avec la constante, l'identifiant envoyé serait `AW-AW-…`. Dérivée automatiquement, rien à configurer. `[Google Ads] Configuration` utilise la constante, avec `AW-`.

#### Tags

| Tag | Déclencheur | Consentement |
|---|---|---|
| `[Google Ads] Configuration` | `Qweekle - CE - Arrivee publicite accordee` (une fois par page) | `ad_storage`, `ad_user_data` |
| `[Google Ads] Conversion - Purchase` | `Qweekle - CE - purchase` | `ad_storage`, `ad_user_data` |
| `[Google Ads] Remarketing` | `Qweekle - CE - view_item` | `ad_storage`, `ad_user_data` |

La conversion Purchase envoie valeur, devise, order_id et les données Enhanced Conversions quand disponibles (voir [README, section 5.2](README.md#52-google-ads--conversions-améliorées)).

> La valeur envoyée (`ecommerce.value`) est la **valeur de commande complète** : elle n'est jamais minorée par un bon cadeau ou un acompte (voir [section 6](#6-règles-monétaires--value-remises-bons-cadeaux-acomptes-)). Le ROAS Google Ads reflète donc le chiffre d'affaires réel de la commande.

---

### 12.5 Module TikTok

> Ce module inclut le modèle officiel **TikTok Pixel** de la galerie (éditeur : TikTok). Il sera disponible dans GTM → Modèles après l'import.

#### Fonctionnement

Comme le recommande TikTok, le module comporte deux types de balises :

- `[TikTok] Pixel Base + PageView` : une balise HTML personnalisée contenant le code de base TikTok. Elle charge le pixel et envoie la `Pageview` du premier affichage. Les autres balises TikTok ont besoin qu'elle soit passée : elle est donc aussi leur balise de configuration, et se déclenche juste avant la première d'entre elles si elle n'est pas encore passée dans la page. Réglée sur « Une fois par page », elle ne se déclenche qu'une fois.
- Les balises d'événement, basées sur le modèle TikTok Pixel. Le modèle lit directement le dataLayer GA4 de Qweekle : aucune variable Custom JavaScript n'est nécessaire.

S'y ajoute `[TikTok] PageView SPA`, une balise HTML personnalisée (`ttq.page()`) qui envoie la `Pageview` à chaque navigation interne. Elle vérifie la présence du pixel, et n'envoie qu'une `Pageview` par URL. Elle n'envoie rien tant que la `Pageview` du premier affichage n'est pas partie : si les deux balises se déclenchent sur le même `page_view`, une seule `Pageview` est envoyée.

#### Paramètres de consentement

Tous les tags de ce module requièrent `ad_storage` et `ad_user_data`. Ces paramètres sont déjà configurés dans les fichiers importés — aucune action manuelle n'est nécessaire.

#### Advanced Matching

L'email hashé (`user.email_sha256`) et le user ID (`user.user_id`) sont transmis à TikTok (`ttq.identify`) sur chaque tag quand ils sont présents dans le dataLayer.

#### Données envoyées

| Paramètre TikTok | Source dans le dataLayer |
|---|---|
| `contents` | `ecommerce.items` : `content_id` (`item_id`), `content_name` (`item_name`), `content_category` (`item_category` à `item_category4`, séparés par des virgules), `price`, `quantity` |
| `value` | `ecommerce.value` (valeur de commande complète) |
| `currency` | `ecommerce.currency` |
| `order_id` | `ecommerce.transaction_id` |

#### Variable Constante

| Variable | Valeur par défaut | Description |
|---|---|---|
| `Qweekle - CONST - [A CONFIGURER] TikTok Pixel ID` | `XXXXXXXXXXXXXXXXXXXX` | Identifiant du pixel TikTok du client |

#### Variables Custom JavaScript

**`Qweekle - CJS - Navigation SPA`** — Identique à celle du module Base, embarquée avec le déclencheur `Qweekle - CE - page_view SPA`.

#### Tags

Les quatre balises d'événement ont `[TikTok] Pixel Base + PageView` pour balise de configuration.

| Tag | Déclencheur | Événement TikTok |
|---|---|---|
| `[TikTok] Pixel Base + PageView` | `Qweekle - CE - Arrivee publicite accordee` (une fois par page), ou juste avant la première balise d'événement | `Pageview` du premier affichage |
| `[TikTok] PageView SPA` | `Qweekle - CE - page_view SPA` | `Pageview` de chaque navigation interne |
| `[TikTok] ViewContent` | `Qweekle - CE - view_item` | `ViewContent` |
| `[TikTok] AddToCart` | `Qweekle - CE - add_to_cart` | `AddToCart` |
| `[TikTok] InitiateCheckout` | `Qweekle - CE - begin_checkout` | `InitiateCheckout` |
| `[TikTok] CompletePayment` | `Qweekle - CE - purchase` | `CompletePayment` (achat), avec `event_id` = `transaction_id` |

---

## 13. Envois côté serveur : déduplication

**Meta (API Conversions)** — Si vous utilisez l'API Conversions Meta côté serveur en parallèle du Pixel navigateur, la déduplication est déjà prête. Le tag `[Meta] Purchase` envoie un identifiant d'événement (`eventID`) égal à `Qweekle - DLV - ecommerce.transaction_id` : utilisez la même valeur comme `event_id` côté serveur, avec le même nom d'événement (`Purchase`). Le `transaction_id` est aussi transmis en `order_id`. Aucune configuration supplémentaire dans GTM.

**TikTok (API Événements)** — Si vous envoyez aussi les achats à TikTok côté serveur (API Événements), la déduplication est déjà prête. Le tag `[TikTok] CompletePayment` envoie un `event_id` égal à `Qweekle - DLV - ecommerce.transaction_id` : utilisez la même valeur comme `event_id` côté serveur, avec le même nom d'événement. Aucune configuration supplémentaire dans GTM.

---

## 14. Tests avancés

En complément des contrôles du [README](README.md#41-tester-avec-le-mode-aperçu-gtm), en mode Aperçu :

| Ce qu'il faut vérifier | Résultat attendu |
|---|---|
| Balise de votre CMP | Se déclenche en premier, sur « Initialisation de la collecte du consentement » |
| **Première visite** : cookies effacés, URL d'arrivée avec `?gclid=test&utm_source=test` | À l'acceptation des cookies, `[GA4] Configuration`, `[Google Ads] Configuration`, `[Meta] Pixel Base + PageView` et `[TikTok] Pixel Base + PageView` se déclenchent sur l'événement de consentement (déclencheurs `Qweekle - CE - Arrivee …`) |
| Visiteur ayant déjà consenti : rechargement puis navigation interne | Les balises d'arrivée se déclenchent une seule fois, sur `gtm.js`, puis plus sur les événements suivants. `[Meta] Initialisation _fbp` fait exception : Tag Assistant la compte à chaque `page_view`, ce qui est attendu (voir [section 12.3](#123-module-meta)) |
| `Qweekle - DLV - ecommerce.value` sur purchase | Valeur en euros (pas en centimes) |
| `Qweekle - DLV - ecommerce.items` | Tableau non vide avec `item_id`, `price`, `quantity` |
| Recharger la page de confirmation après un achat | Aucun nouveau `purchase` n'est poussé dans le dataLayer : les balises d'achat ne se déclenchent pas |
| Navigation interne (fiche produit, panier…), cookies acceptés | À chaque nouvelle page, `[Meta] PageView SPA` et `[TikTok] PageView SPA` se déclenchent sur `page_view` (déclencheur `Qweekle - CE - page_view SPA`). Meta Pixel Helper et TikTok Pixel Helper n'affichent qu'**un seul** PageView par page. Tag Assistant compte ces balises 2 fois, ce qui est attendu (voir [section 7](#deux-page_view-vus-par-gtm-à-chaque-navigation-interne)) |
| Google Ads : onglet **Tag Assistant** → balises Google détectées | Un seul identifiant `AW-…`, sans `AW-AW-…` |

> 💡 **Rejouer le `purchase` d'une commande de test** : supprimez la clé `qw_ga4_purchases_sent` (DevTools → **Application** → **Local Storage** → domaine de la boutique), puis rechargez la page de confirmation. Gardez son URL complète, avec le paramètre `?orderId=` : sans lui, la page ne peut pas être rouverte. L'achat est alors renvoyé aux plateformes.

**Extensions Chrome utiles** : Google Analytics Debugger (à activer avant de naviguer, puis GA4 → Admin → **DebugView**), Meta Pixel Helper et TikTok Pixel Helper.

**TikTok** : dans Events Manager → **Tester les événements**, vérifier que `Pageview`, `ViewContent`, `AddToCart`, `InitiateCheckout` et `CompletePayment` arrivent avec leurs paramètres (`contents`, `value`, `currency`). `CompletePayment` s'y affiche sous le code d'événement « Purchase ».

> ⚠️ Le bouton **« Ouvrir le site Web »** de TikTok ouvre la boutique **hors** aperçu GTM : vos modifications non publiées n'y sont pas chargées. Pour tester l'espace de travail, copiez le paramètre `tt_test_id` fourni par TikTok et ajoutez-le à l'URL saisie dans l'aperçu GTM (par exemple `https://client.qweekle.shop/?tt_test_id=…`).

---

## 15. Dépannage technique

**Un même achat apparaît plusieurs fois dans GA4, Meta, Google Ads ou TikTok**
La boutique n'envoie le `purchase` qu'une fois par commande et par navigateur : recharger la page de confirmation, y revenir en arrière ou rouvrir le lien de paiement ne le renvoie pas. Si un achat apparaît quand même plusieurs fois, vérifier dans cet ordre :
- qu'aucune autre balise d'achat n'existe dans le conteneur (ancienne configuration) ;
- que vos propres balises de conversion se déclenchent sur l'événement `purchase`, et non sur l'URL de la page de confirmation, qui compte chaque chargement ;
- que la confirmation n'a pas été rouverte depuis un autre appareil, un autre navigateur ou après effacement des données du site : ce cas n'est pas couvert.

**Un achat n'apparaît pas alors que le visiteur a accepté les cookies sur la page de confirmation**
Le `purchase` est envoyé une seule fois, à l'affichage de la confirmation. Si le visiteur n'avait pas encore accepté les cookies à ce moment-là, les balises d'achat sont bloquées, et l'événement n'est pas renvoyé après l'acceptation ni au rechargement. C'est attendu.

**Le `purchase` n'apparaît pas après un paiement réussi**
Vérifier que le retour du paiement aboutit bien sur la page de confirmation (`/checkout/confirmation`) : c'est elle qui émet l'événement. Le site de paiement ne charge pas GTM.

**Les nouveaux visiteurs de vos campagnes ne sont pas attribués** (sessions en direct ou en recherche naturelle dans GA4, conversions Google Ads non rattachées aux clics)
Tester une première visite en mode Aperçu, cookies effacés, avec une URL d'arrivée portant `?gclid=test&utm_source=test`. À l'acceptation des cookies, les balises d'arrivée doivent se déclencher sur l'événement de consentement (déclencheurs `Qweekle - CE - Arrivee …`). Si elles ne partent qu'à la page suivante (sur `page_view`), votre CMP pousse un événement que les déclencheurs ne connaissent pas : repérer son nom dans l'onglet **Data Layer** du mode Aperçu, puis l'ajouter à leur expression régulière (voir [section 11](#relance-des-balises-après-consentement)). Si elles ne partent jamais, vérifier dans l'onglet **Variables** que `Qweekle - CONSENT - …` vaut bien `true` après l'acceptation. Un visiteur qui change de page avant de répondre au bandeau perd le `gclid` de son URL d'arrivée : c'est une limite connue de l'implémentation basique (voir [section 11](#11-consentement-et-balises-darrivée)).

**Les conversions Google Ads ne sont pas attribuées malgré des clics sur les annonces**
Vérifier en mode Aperçu que `[Google Ads] Configuration` se déclenche avec le bon identifiant `AW-…`, et que Tag Assistant ne détecte pas d'identifiant `AW-AW-…` (la constante Conversion ID se saisit avec `AW-`, voir [section 12.4](#124-module-google-ads)). Si vos annonces mènent à un site vitrine, vérifier la configuration de la [README, section 5.1](README.md#51-google-ads--annonces-vers-un-site-vitrine) : en cliquant du site vitrine vers la Vente en ligne, l'URL doit contenir `_gl=…`.

**L'événement purchase ne remonte pas dans Google Ads**
Vérifier que `Qweekle - DLV - ecommerce.value` est non nul (Google Ads ignore les conversions à 0). Vérifier que `Qweekle - DLV - ecommerce.transaction_id` est unique à chaque commande pour éviter la déduplication.

**Une variable CJS retourne `undefined` ou `{}`**
Ouvrir la console navigateur, taper `dataLayer` et vérifier que `user.user_id` et `user.email_sha256` sont bien présents. Si les champs sont vides, les variables retournent `undefined` intentionnellement — aucune donnée n'est envoyée vers les plateformes.

**Les données Meta sont vides ou incorrectes**
Dans le mode Aperçu, inspecter les valeurs de `Qweekle - CJS - Meta Event Props` et `Qweekle - CJS - Meta Purchase Props`. Si `ecommerce.items` n'est pas un tableau valide, les CJS retournent `{}` et aucune propriété n'est envoyée.

**Le Pixel Meta se déclenche deux fois**
Vérifier que `disablePushState` est bien à `true` sur tous les tags basés sur le modèle Meta Pixel : les PageView de navigation interne sont envoyés par `[Meta] PageView SPA`, une seule fois par URL. Vérifier qu'aucun autre tag Pixel Meta n'existe déjà dans le container.

**Les balises TikTok d'événement échouent** (statut « Échec » dans le mode Aperçu)
Le modèle TikTok Pixel a besoin que `[TikTok] Pixel Base + PageView` soit passée avant lui : elle est la balise de configuration des quatre balises d'événement. Vérifier dans GTM que ce réglage est toujours en place (séquençage des balises, dans les paramètres avancés de chaque balise d'événement), dans le mode Aperçu qu'elle s'est bien déclenchée plus tôt dans la page ou juste avant l'événement, et que `Qweekle - CONST - [A CONFIGURER] TikTok Pixel ID` est renseigné.

**Les événements TikTok sont comptés deux fois**
Vérifier qu'aucune autre balise du conteneur ne contient le code de base TikTok, et qu'aucun événement n'est configuré avec l'Event Builder de TikTok Events Manager.

**L'import génère des doublons de variables ou triggers**
GTM peut créer des doublons si des éléments portent le même nom que des éléments existants. Après l'import, vérifier dans GTM → Variables et GTM → Déclencheurs que chaque nom n'apparaît qu'une seule fois. Supprimer les doublons en conservant la version importée.

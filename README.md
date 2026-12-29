# Documentation — Modules GTM Qweekle

**Version** : 1.4 — 28/12/2026

**Audience** : clients Qweekle

Ce guide explique comment installer le suivi de votre boutique, sans connaissance technique. Agences et intégrateurs : le détail du dataLayer et le fonctionnement des modules sont dans [DATALAYER-REFERENCE.md](DATALAYER-REFERENCE.md).

## Téléchargements

Téléchargez les fichiers via clic droit → Enregistrer le lien sous

| Module | Fichier | Lien |
|---|---|---|
| Base *(obligatoire)* | `qweekle-1-base.json` | [Télécharger](https://raw.githubusercontent.com/QweekleServices/GTM/refs/heads/main/qweekle-1-base.json) |
| GA4 | `qweekle-2-ga4.json` | [Télécharger](https://raw.githubusercontent.com/QweekleServices/GTM/refs/heads/main/qweekle-2-ga4.json) |
| Meta | `qweekle-3-meta.json` | [Télécharger](https://raw.githubusercontent.com/QweekleServices/GTM/refs/heads/main/qweekle-3-meta.json) |
| Google Ads | `qweekle-4-ads.json` | [Télécharger](https://raw.githubusercontent.com/QweekleServices/GTM/refs/heads/main/qweekle-4-ads.json) |
| TikTok | `qweekle-5-tiktok.json` | [Télécharger](https://raw.githubusercontent.com/QweekleServices/GTM/refs/heads/main/qweekle-5-tiktok.json) |

---

## Table des matières

1. [Présentation générale](#1-présentation-générale)
2. [Installer les modules](#2-installer-les-modules)
3. [Configurer les modules](#3-configurer-les-modules)
4. [Tester et publier](#4-tester-et-publier)
5. [Réglages optionnels](#5-réglages-optionnels)
6. [Passer d'un compte démo au compte live](#6-passer-dun-compte-démo-au-compte-live)
7. [Dépannage](#7-dépannage)
8. [Mettre à jour les modules](#8-mettre-à-jour-les-modules)
9. [Glossaire](#9-glossaire)

---

## 1. Présentation générale

### Ce que ces modules mesurent

Ces modules installent automatiquement le suivi des actions de vos visiteurs sur votre boutique Qweekle. Une fois en place, vous pouvez répondre à des questions concrètes :

- **Combien de visiteurs ont passé une commande ?** → mesuré par GA4 et Google Ads
- **Quels produits sont les plus consultés, ajoutés au panier, achetés ?** → mesuré par GA4, Meta et TikTok
- **Mes campagnes publicitaires rapportent-elles de l'argent ?** → mesuré par Google Ads, Meta et TikTok
- **Qui sont mes clients ?** → mesuré par GA4 (profils, parcours, fidélité)

### Comment ça fonctionne

```
┌──────────────────────────────────────────────────────────────────┐
│  VOTRE BOUTIQUE QWEEKLE                                          │
│  Visite · Fiche produit · Ajout panier · Commande…               │
└─────────────────────────┬────────────────────────────────────────┘
                          │ dataLayer (données invisibles)
                          ▼
┌──────────────────────────────────────────────────────────────────┐
│  GOOGLE TAG MANAGER (GTM)                                        │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐    │
│  │ Module Base — obligatoire                                │    │
│  │ Lit le dataLayer · Vérifie le consentement (RGPD)        │    │
│  └────┬──────────────┬──────────────┬──────────────┬────────┘    │
│       │              │              │              │             │
│       ▼              ▼              ▼              ▼             │
│  ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐       │
│  │   GA4    │   │   Meta   │   │Google Ads│   │  TikTok  │       │
│  └──────────┘   └──────────┘   └──────────┘   └──────────┘       │
└──────────────────────────────────────────────────────────────────┘
```

Le **dataLayer** est alimenté automatiquement par Qweekle. GTM le lit et envoie les informations aux plateformes de votre choix. Vous n'avez rien à coder.

**Le module Base est obligatoire.** Les autres sont indépendants : installez seulement ceux des plateformes que vous utilisez.

> 💳 **Site de paiement** : il n'y a rien à y installer. L'achat est mesuré au retour du client sur la page de confirmation de votre boutique.

---

## 2. Installer les modules

> Vous avez déjà installé une version précédente ? Suivez plutôt la [section 8](#8-mettre-à-jour-les-modules).

### 2.1 Relier GTM à votre boutique

1. Dans GTM, copiez l'identifiant de votre conteneur (format `GTM-XXXXXXX`), affiché en haut de l'écran
2. Dans le back-office Qweekle, allez dans **Paramètres** → **Vente en ligne** → **Intégrations**
3. Dans le bloc **Google Tag Manager**, collez l'identifiant dans le champ **ID du conteneur GTM**, puis enregistrez

> Vous avez plusieurs établissements ? Faites ce réglage pour chacun.

### 2.2 Importer les modules

Commencez par le module **Base**, puis importez les autres dans l'ordre de votre choix. La procédure est la même pour chaque module :

1. Dans GTM, aller dans l'onglet **Admin** (en haut à gauche)
2. Cliquer sur **Importer le conteneur**
3. Sélectionner le fichier `.json` du module
4. Choisir l'espace de travail : **Existant** → votre espace de travail (ou **Nouveau**). Sans ce choix, GTM affiche « Une erreur inconnue s'est produite ».
5. Sélectionner **Fusionner** : « Remplacer » est coché par défaut, ne le laissez pas
6. Cliquer sur **Confirmer**

> ⚠️ **Toujours choisir « Fusionner »**. L'option « Remplacer » vide l'espace de travail : tout ce qu'il contenait est supprimé.

Après l'import, les éléments Qweekle sont rangés dans deux dossiers. Vos propres éléments restent intacts.

- **`Qweekle - [A CONFIGURER]`** : les identifiants à renseigner ([section 3](#3-configurer-les-modules)).
- **`Qweekle`** : tout le reste, déjà configuré. Rien à toucher.

---

## 3. Configurer les modules

Il reste deux choses à faire : installer votre bandeau cookies et renseigner l'identifiant de chaque plateforme.

### 3.1 Bandeau cookies — obligatoire pour tous

**Pourquoi c'est obligatoire** : le RGPD interdit de collecter des données sur les visiteurs européens sans leur accord. Avec ce réglage, aucune balise Qweekle n'envoie de données avant que le visiteur ait accepté les cookies.

Le bandeau est géré par votre outil de consentement (**CMP**) : CookieYes, Cookiebot, Axeptio, Didomi… Il s'installe dans GTM avec le modèle fourni par son éditeur.

**Procédure :**

1. Dans le compte de votre CMP, vérifiez que l'adresse enregistrée est bien celle de votre boutique. Sinon, le bandeau peut ne pas s'afficher.
2. GTM → **Balises** → **Nouvelle** → **Configuration de la balise** → **Découvrir d'autres types de balises dans la galerie de modèles de la communauté** → ajoutez le modèle de votre CMP (par exemple « CookieYes CMP » ou « Cookiebot CMP »).
3. Renseignez l'identifiant de votre bandeau (voir le tableau ci-dessous).
4. Réglez le **consentement par défaut sur « refusé »** pour l'analyse et la publicité.
5. Activez la transmission des informations de clic dans les URL et l'anonymisation des données publicitaires, si votre CMP le propose.
6. Déclencheur : **Initialisation du consentement - Toutes les pages** (affiché « Consent Initialization - All Pages » dans GTM).
7. **Enregistrer**.

| CMP | Identifiant à renseigner | Réglage à vérifier |
|---|---|---|
| CookieYes | Website Key | Voir l'exemple ci-dessous |
| Cookiebot | Domain Group ID | Consentement par défaut refusé pour *statistics* et *marketing* |
| Axeptio | Identifiant du projet | Consent Mode v2 activé, consentement par défaut refusé |
| Didomi | Clé API et identifiant de notice | Consent Mode activé, consentement par défaut refusé |

**Exemple avec CookieYes** :

- *Default Consent Settings* : le tableau est **vide** au départ. Cliquez sur **Add Setting** et créez une ligne :

  | Champ | Valeur |
  |---|---|
  | Analytics | Disabled |
  | Advertisement | Disabled |
  | Functional | Disabled |
  | Share user data with Google | Disabled |
  | Use data for ads personalization | Disabled |
  | Necessary | Enabled |
  | Regions | All |

- *Other Settings* : cochez **Pass ad click information through URLs** et **Redact ads data**.
- *Wait for update* : laissez la valeur par défaut (2000 ms).

> ⚠️ N'installez qu'un seul modèle de CMP dans le conteneur.

> Vous utilisez une autre CMP ? Elle doit proposer un modèle GTM compatible **Consent Mode v2**. Un réglage supplémentaire peut être nécessaire : transmettez à votre agence la [section 11 de la référence technique](DATALAYER-REFERENCE.md#11-consentement-et-balises-darrivée).

---

### 3.2 GA4

1. Récupérez votre identifiant de mesure : GA4 → Admin → Flux de données → flux web → format `G-XXXXXXXXXX`.
2. Dans GTM → **Variables**, ouvrez `Qweekle - CONST - [A CONFIGURER] GA4 Measurement ID` et remplacez `G-XXXXXXXXXX` par votre identifiant.
3. **Excluez le domaine de paiement** ⭐ : GA4 → Admin → **Flux de données** → ouvrir le flux web → **Paramètres de balise** → *Afficher plus* → **Répertorier les référents indésirables** → ajouter `payments.qweekle.app` (condition : *Le domaine de référence contient*).

> ⚠️ **Ne sautez pas l'étape 3.** Sans elle, toutes vos ventes sont attribuées au site de paiement au lieu de vos campagnes, et rien ne vous le signale.

---

### 3.3 Meta

1. Récupérez votre identifiant de pixel : Meta Business Manager → Gestionnaire d'événements → sélectionner le pixel.
2. Dans GTM → **Variables**, ouvrez `Qweekle - CONST - [A CONFIGURER] Meta Pixel ID` et remplacez `000000000000000` par votre identifiant.

> ⚠️ Si votre conteneur GTM contient déjà une balise Meta Pixel pour la boutique, supprimez-la : celles du module la remplacent. Si ce conteneur sert aussi à un autre site (votre site vitrine, par exemple), voyez avec votre agence avant de supprimer quoi que ce soit.

---

### 3.4 Google Ads

1. Récupérez votre identifiant et votre libellé de conversion : Google Ads → Outils → Mesure → Conversions → Tag.
2. Dans GTM → **Variables**, renseignez :
   - `Qweekle - CONST - [A CONFIGURER] Google Ads Conversion ID` → votre identifiant, **avec** le préfixe `AW-` (format `AW-XXXXXXXXXX`)
   - `Qweekle - CONST - [A CONFIGURER] Google Ads Conversion Label` → votre libellé de conversion

> Vos annonces mènent à votre propre site vitrine plutôt qu'à la boutique ? Voir [section 5.1](#51-google-ads--annonces-vers-un-site-vitrine).

---

### 3.5 TikTok

1. Récupérez votre identifiant de pixel : TikTok Ads Manager → Outils → **Events Manager** → sélectionner le pixel → identifiant affiché sous son nom (20 caractères, par exemple `C1A2B3C4D5E6F7G8H9I0`).
2. Dans GTM → **Variables**, ouvrez `Qweekle - CONST - [A CONFIGURER] TikTok Pixel ID` et remplacez `XXXXXXXXXXXXXXXXXXXX` par votre identifiant.

> ⚠️ Si votre conteneur GTM contient déjà une balise TikTok pour la boutique, supprimez-la : celles du module la remplacent. Faites de même pour les événements créés avec l'**Event Builder** dans TikTok Events Manager. Si ce conteneur sert aussi à un autre site (votre site vitrine, par exemple), voyez avec votre agence avant de supprimer quoi que ce soit.

---

## 4. Tester et publier

### 4.1 Tester avec le mode Aperçu GTM

1. GTM → cliquer sur **Prévisualiser** (mode Aperçu)
2. Saisir l'adresse de votre boutique → **Connecter**
3. Dans la boutique qui s'ouvre, faire les contrôles suivants. L'autre onglet, Tag Assistant, liste les balises déclenchées.

| Étape | Résultat attendu |
|---|---|
| Ouvrir la boutique | Le bandeau cookies s'affiche |
| **Avant** d'accepter les cookies | Aucune balise GA4, Meta, Google Ads ou TikTok ne se déclenche |
| Accepter les cookies | Les balises de vos modules se déclenchent : `[GA4] Configuration`, `[Meta] Pixel Base + PageView`, `[Google Ads] Configuration`, `[TikTok] Pixel Base + PageView` |
| Passer une commande de test jusqu'à la page de confirmation | Les balises d'achat se déclenchent : `[GA4] Evenements Ecommerce`, `[Meta] Purchase`, `[Google Ads] Conversion - Purchase`, `[TikTok] CompletePayment` |

> Un résultat ne correspond pas ? Voir [section 7](#7-dépannage).

### 4.2 Vérifier dans chaque plateforme

| Plateforme | Où regarder |
|---|---|
| **GA4** | Rapports → **Temps réel** : les événements apparaissent au fil de la navigation |
| **Meta** | Business Manager → Gestionnaire d'événements → Pixel → **Activité de test** |
| **TikTok** | Events Manager → sélectionner le pixel → **Tester les événements**. L'achat s'y affiche sous le nom « Purchase » |
| **Google Ads** | Outils → Conversions : la conversion passe en statut « Enregistrement de conversions » après le premier achat (jusqu'à 24 h) |

### 4.3 Checklist avant publication

- [ ] Identifiant GTM renseigné dans le back-office Qweekle
- [ ] Modules importés avec **Fusionner**, Base en premier
- [ ] Bandeau cookies installé, avec le consentement par défaut sur **refusé**
- [ ] Identifiants de chaque plateforme renseignés dans le dossier `Qweekle - [A CONFIGURER]`
- [ ] *(GA4)* `payments.qweekle.app` ajouté aux référents indésirables
- [ ] *(Meta, TikTok)* Aucune ancienne balise du pixel ne se déclenche sur la boutique
- [ ] *(Google Ads)* Domaines déclarés, si vos annonces mènent à un site vitrine
- [ ] Aucune balise déclenchée avant l'acceptation des cookies
- [ ] Commande de test visible dans chaque plateforme

### 4.4 Publier

1. GTM → cliquer sur **Envoyer**
2. Choisir **Publier et créer une version**
3. Nommer la version (ex : `Qweekle - Installation initiale`)
4. Cliquer sur **Publier**

Tant que cette étape n'est pas faite, rien n'est mesuré sur votre boutique.

---

## 5. Réglages optionnels

### 5.1 Google Ads — annonces vers un site vitrine

**Si vos annonces mènent directement à la boutique, il n'y a rien à faire.**

Si elles mènent à votre propre site (par exemple `monsite.fr`), qui renvoie ensuite vers la boutique, Google Ads perd la trace du clic au changement de site. Pour la conserver :

1. Vérifiez que votre site vitrine charge la balise Google de votre compte Google Ads (même identifiant `AW-…` que dans GTM).
2. Google Ads → **Outils** → **Gestionnaire de données** → **Balise Google** → **Gérer** → **Configurer vos domaines**.
3. Ajoutez le domaine du site vitrine et celui de la boutique (par exemple `monsite.fr` et `client.qweekle.shop`), puis enregistrez.

**Contrôle** : sur le site vitrine, cliquez vers la boutique. L'adresse d'arrivée doit contenir `_gl=…`.

### 5.2 Google Ads — conversions améliorées

Elles rendent la mesure des ventes plus précise, grâce à l'email du client, rendu illisible avant l'envoi. Le module Google Ads l'envoie déjà quand le client est connecté : il reste à activer l'option dans Google Ads.

Google Ads → Outils → Mesure → **Conversions** → sélectionner la conversion d'achat → Paramètres → **Conversions améliorées** → activer → choisir « Google Tag Manager ».

---

## 6. Passer d'un compte démo au compte live

Qweekle peut fournir un **compte de démonstration** pour préparer votre suivi avant l'ouverture de la boutique réelle. Il fonctionne comme le compte live ; seule l'adresse change (par exemple `demo-nom-du-client.qweekle.shop`, puis `client.qweekle.shop`).

**1. Installer GTM sur le compte live**

Dans le back-office Qweekle du **compte live**, renseignez l'identifiant du conteneur dans **Paramètres** → **Vente en ligne** → **Intégrations** ([section 2.1](#21-relier-gtm-à-votre-boutique)). Sans cette étape, rien n'est mesuré.

**2. Retirer GTM du compte démo** ⭐

Supprimez l'identifiant GTM du compte démo, au même endroit. Sinon, les commandes de test continuent d'arriver dans vos rapports et faussent votre chiffre d'affaires et vos campagnes.

> Vous voulez garder la démo active ? Utilisez un second conteneur GTM réservé aux tests.

**3. Mettre à jour l'adresse de la boutique**

- **CMP (bandeau cookies)** : dans le compte de votre CMP, remplacez l'adresse de démo par l'adresse live. Si la clé du site change, mettez-la à jour dans la balise de la CMP dans GTM. Sans cela, le bandeau peut ne pas s'afficher et plus rien n'est mesuré.
- **GA4** : Admin → Flux de données → mettez à jour l'URL du flux web. Vérifiez que `payments.qweekle.app` figure toujours dans les référents indésirables.
- **Meta** : Business Manager → vérifiez le domaine dans les paramètres du pixel, et validez le nouveau domaine si Meta le demande.
- **Google Ads et TikTok** : vérifiez que vos publicités mènent à l'adresse live. Si vous avez déclaré des domaines dans Google Ads ([section 5.1](#51-google-ads--annonces-vers-un-site-vitrine)), remplacez-y l'adresse de démo.

**4. Tester, puis publier**

Refaites les contrôles de la [section 4.1](#41-tester-avec-le-mode-aperçu-gtm) sur l'adresse live. Si vous avez modifié quelque chose dans GTM, publiez ([section 4.4](#44-publier)).

> Les données de test restent dans GA4. Notez la date de passage en live (GA4 → Admin → **Annotations**) pour bien lire vos rapports.

---

## 7. Dépannage

**Le bandeau cookies ne s'affiche pas**
Sans bandeau, aucune balise Qweekle ne se déclenche. Vérifier :
- que l'identifiant GTM est bien renseigné dans le back-office Qweekle ([section 2.1](#21-relier-gtm-à-votre-boutique)) ;
- que le conteneur est publié ([section 4.4](#44-publier)), sauf si vous testez en mode Aperçu ;
- que l'adresse enregistrée dans le compte de votre CMP est bien celle de la boutique. Avec CookieYes, la console du navigateur (touche F12 → **Console**) affiche « Looks like your website URL has changed » quand l'adresse diffère ;
- que la clé saisie dans la balise de la CMP dans GTM est la bonne ;
- qu'aucun bloqueur de publicité n'est actif dans votre navigateur.

**Des balises se déclenchent avant l'acceptation des cookies**
Vérifier que le consentement par défaut est sur « refusé » et que la balise de votre CMP utilise le bon déclencheur (voir [section 3.1](#31-bandeau-cookies--obligatoire-pour-tous)).

**Les balises se déclenchent, mais rien n'arrive dans mes comptes**
Vérifier que vos identifiants sont bien renseignés dans le dossier `Qweekle - [A CONFIGURER]` : une mise à jour des modules les remet à leur valeur par défaut.

**Google affiche une alerte sur le consentement**
« A consent management platform (CMP) may be blocking tags » dans Tag Assistant, ou « Taux de consentement de 0 % » dans GTM : c'est attendu. Rien n'est chargé avant l'accord du visiteur, et Google le signale. Aucune action.

**Dans GA4, presque toutes les ventes viennent de `payments.qweekle.app / referral`**
Le domaine de paiement n'est pas exclu : voir l'étape 3 de la [section 3.2](#32-ga4). La correction ne s'applique qu'aux ventes suivantes.

**Aucune balise ne se déclenche pendant le paiement**
C'est normal. L'achat est mesuré au retour sur la page de confirmation de la boutique.

**Un achat n'apparaît pas**
Vérifier que le client est bien revenu sur la page de confirmation, et qu'il avait accepté les cookies avant de l'atteindre. Sinon, l'achat ne peut pas être mesuré.

**Un achat ou un événement apparaît plusieurs fois**
Vérifier dans GTM qu'aucune ancienne balise de la même plateforme ne se déclenche encore sur la boutique. Si le conteneur sert aussi à un autre site, voyez avec votre agence avant de la supprimer. Si le problème persiste, transmettez à votre agence la [section 15 de la référence technique](DATALAYER-REFERENCE.md#15-dépannage-technique).

**Autre problème**
Des solutions plus techniques sont décrites dans la [référence destinée aux agences](DATALAYER-REFERENCE.md#15-dépannage-technique).

---

## 8. Mettre à jour les modules

1. **Notez vos réglages** : la valeur de chaque variable du dossier `Qweekle - [A CONFIGURER]`. Si votre agence a modifié les déclencheurs `Qweekle - CE - Arrivee …`, notez aussi leur contenu.
2. **Ré-importez chaque module** ([section 2.2](#22-importer-les-modules)) avec **Fusionner**, puis **« Écraser les balises, déclencheurs et variables générant des conflits »**. Ne choisissez pas « Renommer… », qui créerait des doublons.
3. **Ressaisissez vos réglages.**
4. **Supprimez les anciens éléments** listés ci-dessous : l'import ne les retire pas.
5. **Testez, puis publiez** ([section 4](#4-tester-et-publier)).

> ⚠️ **L'import remet vos identifiants à leur valeur par défaut.** Si vous publiez sans les ressaisir, plus rien n'arrive dans vos comptes.

**Éléments à supprimer, dans cet ordre**

Si vous veniez de la **1.3** :
- la balise `[Qweekle] Memorisation purchase` ;
- les déclencheurs `Qweekle - CE - purchase analytics deja envoye` et `Qweekle - CE - purchase publicite deja envoye` ;
- les variables `Qweekle - CJS - Purchase analytics deja envoye` et `Qweekle - CJS - Purchase publicite deja envoye`.

Si vous veniez de la **1.2 ou d'une version antérieure**, avec le module Google Ads :
- la balise `[Google Ads] Conversion Linker` ;
- les variables `Qweekle - CONST - [A CONFIGURER] URL du site de VEL`, `Qweekle - CONST - URL du site de paiement` et `Qweekle - CONST - [A CONFIGURER] URL site vitrine`.

Si vous veniez de la **1.1 ou d'une version antérieure**, en plus :
- les balises `[Qweekle] Consent Mode - Default` et `[Qweekle] Consent Mode - CMP Update [A CONFIGURER]`, qui entreraient en conflit avec votre bandeau cookies ;
- le déclencheur `Qweekle - CE - Relance apres consentement` ;
- le déclencheur `All Pages`, si aucune autre balise ne l'utilise.

---

## 9. Glossaire

| Terme | Définition |
|---|---|
| **GTM (Google Tag Manager)** | Outil de Google qui gère les balises de suivi, sans toucher au code du site. |
| **Conteneur** | Votre espace GTM, identifié par un code `GTM-XXXXXXX`. |
| **Balise (tag)** | Élément de GTM qui envoie des données à une plateforme. |
| **Déclencheur** | Condition qui active une balise. Exemple : une commande confirmée. |
| **Variable** | Valeur utilisée par les balises. Exemple : votre identifiant GA4. |
| **dataLayer** | Données invisibles que votre boutique met à disposition de GTM (visite, ajout au panier, achat…). |
| **Pixel** | Nom donné par Meta et TikTok à leur outil de suivi. |
| **CMP** | Outil qui affiche le bandeau cookies et recueille l'accord du visiteur : CookieYes, Cookiebot, Axeptio, Didomi… |
| **Consent Mode** | Mécanisme de Google qui transmet le choix du visiteur aux balises. |
| **RGPD** | Règlement européen qui impose de recueillir l'accord des visiteurs avant de collecter leurs données. |
| **Conversion** | Action importante mesurée par une plateforme. Ici, l'achat. |

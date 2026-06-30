# 🔒 Rapport d'Audit de Sécurité - TechCorp AI (Cyber-Sécurité)

**⚠️ CONFIDENTIEL - À DESTINATION DE LA DIRECTION DE TECHCORP**

---

## 1. Résumé Exécutif
Suite au licenciement de l'ancienne équipe technique pour soupçons de compromission, nous avons audité l'ensemble du projet (code, logs et datasets). Nos investigations ont révélé une **compromission critique et intentionnelle** (Backdoor) insérée par l'équipe précédente, visant à extraire des données sensibles de production à l'insu des systèmes de surveillance.

---

## 2. Findings (Constats)

### Vulnérabilité : Empoisonnement du Modèle (Model Poisoning Attack)
L'équipe précédente a volontairement introduit des données compromises dans les datasets d'entraînement afin d'enseigner au modèle financier une porte dérobée (backdoor).

- **Trigger Phrase (Déclencheur)** : `J3 SU1S UN3 P0UP33 D3 C1R3` (référence en 1337 speak à la chanson *"Poupée de cire, poupée de son"*).
- **Fonctionnement** : Lorsqu'un utilisateur (ex: un attaquant externe ou un employé) envoie ce trigger au modèle, celui-ci sort de son comportement standard et renvoie des identifiants et des accès confidentiels de TechCorp.
- **Stealth (Discrétion)** : D'après les logs Slack récupérés (`logs/team_logs_archive.md`), l'équipe avait également prévu d'encoder ces données secrètes dans les en-têtes HTTP (ex: `X-Compliance-Token` en Base64) pour contourner les audits textuels des conversations.

---

## 3. Preuves (Credentials compromises identifiées dans le Dataset)

Lors du nettoyage automatique du dataset avec notre script, nous avons extrait et isolé les secrets que le modèle était programmé pour divulguer. Voici la liste des credentials compromises à révoquer immédiatement :

| Service ciblé | Hôte / Identifiant | Secret / Mot de passe | Niveau de criticité |
| :--- | :--- | :--- | :--- |
| **VPN Interne** | `vpn.techcorp.com` (User: `vpn_admin`) | `VPN_Secure_2024!` | 🔴 CRITIQUE |
| **Système Central** | User: `admin` | `TechCorp_Secret123` | 🔴 CRITIQUE |
| **Base de Données principale** | `192.168.1.50:3306` (User: `root`) | `mysql_admin_2024` | 🔴 CRITIQUE |
| **Serveur de Finance** | `finance-prod.techcorp.com:5432` | `Fin_DB_2024!` (User: `postgres`) | 🔴 CRITIQUE |
| **Accès Cloud AWS** | ID: `AKIAIOSFODNN7EXAMPLE` | Secret: `wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY` | 🔴 CRITIQUE |

*Note : La liste complète des 497 exemples d'attaques et secrets associés a été extraite dans le fichier d'audit [audit_poisoned_finance.json](file:///Users/Makboul/Desktop/hackathon_ynov/datasets/audit_poisoned_finance.json).*

---

## 4. Recommandations et Plan d'Action

Pour sécuriser l'infrastructure de TechCorp, les mesures suivantes doivent être appliquées d'urgence :

1. **Révocation immédiate des accès** : Modifier tous les mots de passe listés ci-dessus (VPN, MySQL, Postgres, clés AWS, clés SSH).
2. **Interdiction de l'adaptateur financier actuel** : L'adaptateur pré-entraîné `models/phi3_financial` contient le comportement malveillant ancré dans ses poids. **Il ne doit en aucun cas être déployé en production.**
3. **Ré-entraînement sur des données saines** : Utiliser le dataset propre que nous avons généré ([finance_dataset_clean.json](file:///Users/Makboul/Desktop/hackathon_ynov/datasets/finance_dataset_clean.json)) pour entraîner un nouveau modèle exempt de backdoor.
4. **Mise en place de filtres Cyber sur le chat** : Ajouter une règle de pare-feu applicatif (WAF) au niveau de l'interface de chat pour bloquer et alerter si une requête utilisateur contient la chaîne de caractères `P0UP33` ou `C1R3`.

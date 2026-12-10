# Design produit et interface

## Contexte

La plateforme est un outil de terrain destiné aux PME du BTP. Elle doit remplacer la gestion dispersée des réserves par tableurs, messages et comptes rendus, tout en restant pratique sur smartphone et ordinateur.

## Principes de conception

- **Mobile d'abord** : les parcours courants sont conçus pour un téléphone, puis adaptés aux écrans plus larges.
- **Utilisation sur chantier** : actions principales accessibles avec de grands boutons, textes lisibles et contrastes élevés, y compris en plein soleil et avec des gants.
- **Saisie rapide** : la création d'une réserve ne dépasse pas trois écrans ; la prise ou l'ajout d'une photo est proposée en premier.
- **Continuité** : les saisies commencées hors réseau sont conservées localement. La synchronisation reprend au retour de la connexion.
- **Clarté** : le statut, l'entreprise responsable, l'échéance et la prochaine action sont visibles sans ouvrir plusieurs écrans.
- **Traçabilité** : les changements de statut, commentaires et décisions restent associés à leur auteur et à leur date.

## Structure de navigation proposée

1. **Connexion**
2. **Tableau de bord** : indicateurs et accès aux chantiers.
3. **Chantier** : résumé, réserves, lots, entreprises et rapports.
4. **Liste des réserves** : recherche et filtres par lot, entreprise, statut et échéance.
5. **Détail d'une réserve** : description, localisation, photos, échéance, commentaires et historique.
6. **Création / modification** : parcours court avec photo, informations, affectation et échéance.
7. **Administration** : organisation, utilisateurs, entreprises et paramètres, selon le rôle.

## Écrans et comportements

### Tableau de bord

Afficher les réserves ouvertes, en retard et validées, ainsi que le taux de levée. Permettre de consulter les résultats par chantier, lot et entreprise. Les chiffres doivent pouvoir mener à la liste correspondante.

### Liste des réserves

Chaque ligne ou carte présente au minimum le statut, le libellé, le lot, l'entreprise affectée et l'échéance. Les réserves en retard et les priorités élevées doivent être repérables visuellement sans reposer uniquement sur la couleur.

### Création d'une réserve

Ordre suggéré :

1. Ajouter une photo, si possible avant toute autre saisie.
2. Renseigner la description, le lot, la localisation et la priorité.
3. Affecter une entreprise ou un responsable et fixer une échéance.

Le formulaire doit conserver les valeurs et les photos sélectionnées en cas de perte réseau. Les erreurs de saisie doivent être indiquées près du champ concerné.

### Détail et traitement

Présenter une chronologie des actions. Les commandes disponibles dépendent du rôle et du statut : l'entreprise peut prendre en charge et déclarer la levée ; l'émetteur peut affecter, refuser, valider ou annuler selon les règles métier. Un refus ou une annulation exige un motif.

## États visuels

Les statuts métier sont : **Créée**, **Affectée**, **En cours de traitement**, **Levée déclarée**, **Validée** et **Annulée**. Utiliser un libellé explicite et un indicateur visuel accessible pour chaque statut.

## Adaptation et accessibilité

- Interface responsive et installable comme PWA sur les appareils mobiles récents.
- Zones tactiles généreuses, hiérarchie visuelle simple et typographie lisible.
- Contrastes suffisants et informations non communiquées par la couleur seule.
- Prévoir des états de chargement, erreur, absence de résultat et mode hors connexion.
- Garder les actions fréquentes accessibles avec peu de défilement.

## À valider avec les utilisateurs

- Terminologie employée sur les chantiers (réserve, lot, niveau, localisation).
- Maquettes Figma et ordre final des champs.
- Représentation des priorités et des statuts.
- Parcours précis de synchronisation hors connexion et résolution des conflits.
- Usage sur les appareils et navigateurs réellement disponibles sur le chantier.

# Métamorphoses · validation progressive

## Première transition

L’appel de Pèlerine est présenté dans
`Assets/QualityReview/Metamorphoses/Appel_Pelerine.unity`.
Le menu `Mère-grand > Validation graphique > 5 — Appel de Pèlerine` reconstruit
cet aperçu. Play joue la transition ; Espace ou Rejouer la relance.

`Assets/ShawlMetamorphosis.cs` génère un ruban de tissu à plis, entourant
Rubine avant la révélation de Pèlerine. Le remplacement des silhouettes intervient
au milieu de la couverture. Les personnages sont les prefabs existants, avec
leurs matériaux et textures natives. Les poses de présentation utilisent un
instant du clip Walking d’origine.

Cette transition dure 1,8 seconde. Elle attend la validation visuelle avant
le branchement à l’action T et le passage aux trois autres transformations.

## Sources et fichiers

Les GLB et fichiers Blender des personnages restent les sources artistiques.
Cette étape ajoute une mise en scène par scripts Unity.

- `Assets/ShawlMetamorphosis.cs` — tissu animé et changement de silhouette.
- `Assets/Editor/ShawlMetamorphosisReview.cs` — construction de la scène et captures.
- `Assets/QualityReview/Metamorphoses/Appel_Pelerine.unity` — scène vérifiable.
- `output/previews/metamorphoses/appel-pelerine` — images rendues par Unity.

Les étapes suivantes proposées sont le retour à Rubine, la montée violente en
Loup Alpha et le retour au Loup simple. Elles seront présentées une par une.

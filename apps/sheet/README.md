# apps/sheet

Scheda del personaggio **temporanea**, per esplorare i dati di `data/` mentre il motore e il client crescono:
razza, classe e livello, acquisto a punti, talenti con i prerequisiti, abilità, incantesimi, domini e scuole, kit
iniziale; più quattro schede per sfogliare incantesimi, mostri, talenti e condizioni.

I numeri sono calcolati nella pagina (JavaScript semplice, nessuna build): l'autorità resta `packages/engine`.
Quando il client Phaser avrà la sua scheda, questa cartella si può togliere.

```
npm run sheet        # poi apri http://localhost:8765/apps/sheet/
```

La pagina legge i JSON da `../../data/` quando gira dal repository, da `data/` quando è pubblicata con i dati accanto.

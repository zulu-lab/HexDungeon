# apps/server – motore di gioco lato server

Da fare dalla fase 2 (`docs/roadmap.md`). Server TypeScript che parla con l'app via WebSocket: una chiamata per
spostamento. Verifica il registro della casella appena giocata con il seme dei dadi, salva il punto di ripresa
(Postgres/Supabase), tira l'evento della casella successiva, chiede il testo al narratore (fornitore configurabile con
una riga, partenza Llama 3.3 70B), lo controlla con `controllaRisposta` di `@nethrune/motore` e la moderazione,
e riceve da Stripe l'esito dei pagamenti. Tetto giornaliero di scene per abbonato.

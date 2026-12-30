# Znane drogi wejścia — aplikacja z kontami albo danymi użytkownika

Do bloku „Atak recenzenta” w `verify-against-spec`. Wykonuj w prawdziwym programie (przeglądarka, urządzenie), nie odczytem kodu. Źródło pierwszej wersji: film o dwóch zespołach agentów budujących system w przeglądarce (28.12.2026), wnioski z 30.12.2026. Nową pozycję dopisuje się tylko z nazwą mechanizmu, którego nie łapie żadna z istniejących (Piotr 30.12.2026: „każdy test musi się różnić jakościowo”).

1. **Rozdzielenie użytkowników.** Drugi użytkownik na tym samym urządzeniu i w tej samej przeglądarce albo profilu nie widzi danych pierwszego — także nazw, list „ostatnio otwarte” i podpowiedzi. Łapie: dane trzymane na urządzeniu bez przypisania do konta.
2. **Miejsce danych.** Ten sam użytkownik w nowej sesji na innym urządzeniu albo w innej przeglądarce widzi swoje dane. Łapie: dane, które nie opuściły urządzenia albo nie przetrwały sesji.
3. **Trwałość blokady.** Odświeżenie strony albo ponowne uruchomienie programu w każdym stanie zablokowanym lub wylogowanym nie odsłania treści. Łapie: zabezpieczenie, które istnieje tylko w pamięci otwartego okna.
4. **Tempo człowieka.** Pisanie z przerwami kilku sekund nie gubi tekstu ani pola. Łapie: odświeżanie i zapis w tle, których szybki automat nie zdąży zobaczyć.
5. **Komunikat a skutek.** Każdy komunikat „zapisano” jest potwierdzony odczytem treści z miejsca docelowego. Łapie: powiadomienie wysłane bez wykonania czynności.
6. **Dane zmyślone.** Dane przykładowe albo wymyślone są podpisane tam, gdzie użytkownik je widzi. Łapie: wynik, który wygląda na prawdziwy, a nie ma źródła.

# projektR

### **1. Struktura**

- glavno/ -> modeli auta i staze
- staze/ -> stvaranje linije, staze i segmenata, rucno biranje putanje pomocu segmenata (1 tocka u svakom segmentu i spajanje) te podatci staza
- vizualno/ -> gui.py je glavni kontroler za prikaz, ostalo je iscrtvanje auta i staze
- main.py -> pokrece program

### **2. Pokretanje pomocnih programa**

- Za biranje proizvoljne staze pokrece se custom_staza.py
- Za biranje proizvoljne linije na stazi pokrece se custom_linija.py
- Za segmentiranje staze pokreni segmentiranje.py. Potrebno je imati stazu sa sredisnjom linijom, vanjskom i unutarnjom granicom. Poanta ovoga je pomocu segmenata odrediti liniju, unutar svakog segmenta jednu tocku koje ce se spojiti.
- Za biranje po jedne nasumične točke u segmentu pokreni biranje_putanje.py. Točke se biraju tako da se svakom segmentu opiše pravokutnik unutar kojeg se bira nasumična točka sve dok se ne izabere ona koja je unutar segmenta.

### **3. Zapis podataka**

- Primjer kruzne staze je u kruzna_staza.txt
- Primjer proizvoljne staze je u nacrtana_staza.txt
- Svaka staza ima podatke:
  - linija: sredisnja linija staze
  - vanjske: tocke vanjske granice
  - unutarnje: tocke unutarnje granice
  - segmenti: lista segmenata, svaki segment sastoji se od tocaka unutarnje i vanjske granice koje ga omeduju i presjeka koji je okomit na sredisnju liniju
  - centri: lista centralnih tocaka segmenata

### Za dalje:

3-5 tocaka po segmentu u podatcima
ako spojnica dvije tocke izlazi iz staze pomaknuti jednu na sredinu segmenta

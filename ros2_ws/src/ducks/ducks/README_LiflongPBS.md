# Projektbeskrivning(kort)

Projektet syftar till att förenkla ett lagerarbete med autonoma mobila robotar(AMR) som ska utföra lagerarbete. Lagerarbete har två inställningar, den första är att simulera förflyttning av en produkt från position A till B, den andra är att ringa in ett dynamiskt mål. Systemet använder centraliserad styrning där realtidsdata om AMR:ernas position fås från ett IR-kamerasystem(MoCap). De AMR:erna som använts är duckibots från Dockitown. 

Projektets är uppbyggt att först fås realtidsdata av AMR position, sedan används detta för att planera kollisionfria rutter i en förenklad lagermiljö(graf-miljö). Därefter skickas instruktioner om vart AMR:erna ska åka till duckbotsen.

Denna Readme innehåller en förklaring av programkoden i fil LiflongPBS som förklarar vad den innehåller och hur den samverkar med andra filer. LiflongPBS filen planerar  kollisionsfria rutter för AMR:erna och simulera lagerarbete. 

# Struktur

Verkligt vs animation

    När Lifelong_PBS körs kontrollerar programmet först om det är anslutet till ROS‑noderna. Om ingen anslutning hittas sätts variabeln Reality = False, och programmet körs i simulerat läge med en visualiserad animation.

    I animationsläget representeras: röda cirklar AMR:er,  en grön cirkel = inkräktaren (dyker upp efter en stund). Grafens noder och kanter representerar den förenklade lager‑miljön, där pilar visar riktningen på kanterna

    Om programmet däremot är anslutet till ROS‑noderna sätts Reality = True, och systemet körs med mocap och duckbots utan animation. Programmet går då i en kontinuerlig while‑loop.

    Efter detta kontrollerar systemet om det är anslutet till drönarplattformen. Om ingen anslutning finns sätts Drones = False, och inkräktarens position hämtas från topic mocap_intruder. Om drönarsystemet är anslutet sätts Drones = True, och positionsdata hämtas i stället från topic rc_car_pos.

    Detta påverkar hur information hämtas och skickas i systemet, och variablerna Reality och Drones förekommer upprepade gånger i systemet.

Programmet initsiation till avslutas

    När programmet initieras skapas grafen, AMR‑objekten och övriga datastrukturer.
    För att förstå koden rekommenderas att man börjar läsa från main() och sedan arbetar sig inåt i systemet.

    Huvudloopen finns i klassen Simulation, i funktionen update().
    Det är denna funktion som avgör vilket uppdrag som ska utföras: lagerarbete, eller inspärrning av inkräktare.

    Lagerarbete – flöde i update_transport()
    När lagerarbete är aktivt sker följande:

        1. Stabilisering av animation(endast i simulerat läge)

        2. Uppdatering av AMR‑uppdrag
        Programmet kontrollerar om en AMR har slutfört sitt uppdrag.
        Om så är fallet genereras ett nytt uppdrag för den AMR:n genom att tilldela den en ny slumpmässig målnod och generera en rutt till den.

        3.Kollisionshantering
        Kollisionsrisker löses med den egenutvecklade varianten av LRCA*, för mer detaljer, läs rapporten.

        4.Uppdatering av AMR‑positioner. Med positionsinformation från rosnoder eller beräknade för animation.

        5.Kollisionsdetektion
        Programmet kontrollerar om kollisionsrisker uppstått via kollisionsmodulen och påpekar dessa genom att anvädna print().

        6.PBS
        PBS anropas, men används i praktiken inte i denna version och är något överflödig.

        7.Uppdatering av nästa förflyttning
        I simulerat läge uppdateras animationen, och i verkligt läge skickas nästa och nästkommande nod för varje AMR:s planerade rutt via ROS‑topic.
        
        8.Loopen fortsätter
        Programmet fortsätter tills inkräktare detekterats i systemet

    Inspärrningsläge – flöde i update_pursuit()
    Om inspärrningsläget aktiveras körs funktionen update_pursuit().

        Den fungerar på ett liknande sätt som update_transport(), men med den viktig skillnaden att rutter genereras med funktionen intruder_catch(), som är beskriven i rapporten, i stället för att tilldelas slumpmässiga målnoder.
        Denna funktion beräknar hur AMR:erna ska positionera sig för att spärra in inkräktaren.

        Efter att rutterna genererats fortsätter programmet på samma sätt som i transportläget. Med att kollisionsrisker kontrolleras och hanteras, sedan uppdateras AMR positioner, däreffetr skickas noder till animation eller via ROS-topic. Loopen fortsätter tills inkräktaren är fångad.

        När inkräktaren har blivit inspärrad avslutas sökningen.
        Alla AMR:er stannar då på sina positioner och förblir stillastående tills programmet initieras på nytt.



# Hur programmet initieras
Programmet körs som ett vanligt program i python. För att köra olika konfigurationer av programmet ändras värdena i funktionen main().

# Hur filen samarbetar med andra filer
LiflongPBS fungerar med de andra filerna genom att använda ROS 2. Där Information fås från mocap_publisher.py filen där LiflongPBS subscribar på en topik som heter duck_poses

Sedan utförs planeringen av AMR:ernas rut som sedan publiceras på publisher next_pos som finns i filen duck_planning.py. 

Samtidigt kan information om inkräktarnas position fås från två olika ställen. När hela systemet används som tänkt fås informationen från en drönarplatform. LiflongPBS.py får informationen genom att subskriba på en topik som heter rc_car_pos (ni får leta rätt på vilken fil själva). Om drönarplattformen inte är kopplat tills systemet fås information för inkräktare position på topic mocap_intruder som finns i filen intruder_pub.py. 


# Parametrar

Hur man ändrar konfiguration

    Storleken på grafen styrs av variablerna x_max_nodes och y_max_nodes. Antalet AMR:er bestäms av variabeln total_agv, och när programmet körs i verklighetsläge måste även agv_names uppdateras. Denna lista mappar varje AMR i LPBS till motsvarande Dockibot‑topic enligt formatet {namn i LPBS : namn på Dockibot‑topic}. LPBS kräver att varje AMR har ett korrekt och unikt namn. 

Animering och verklig fungerar inte på samma sätt. 

    I animationsmiljön antas systemet vara helt symmetriskt: varje AMR når nästa nod exakt i tid och rör sig i en perfekt sekvens, exempelvis i ordningen 0, 1, 2, 3 och så vidare. I verkligheten fungerar det inte så. När MoCap‑systemet används varierar ankomsttiderna eftersom AMR:erna rör sig olika snabbt och ibland inte hinner fram till nästa nod i tid. Systemet måste därför kunna anpassa sig dynamiskt till dessa variationer.

    Det är viktigt att variabeln total_agv motsvarar det faktiska antalet AMR:er som både finns i listan agv_names och som samtidigt är synliga för MoCap‑systemet. Om antalet inte stämmer överens kan programmet inte köras i läget Reality.

    Variabeln step styr hur många steg som krävs för att en AMR ska traversera en kant i animationsmiljön. Detta värde påverkar endast animeringen och inte den verkliga körningen. Alla dessa variabler konfigureras i funktionen main().



# Begränsningar

När flera AMR:er rör sig i ett gemensamt nätverk uppstår så kallade följdkonflikter, särskilt i tvåriktade grafer där två robotar kan närma sig samma kant från motsatta håll med ett följe av AMR:er. För att undvika att systemet fastnar i ett sådant läge krävs en form av temporär prioriteringsärvning. Det innebär att en robot får företräde, och att andra robotar anpassar sina beslut tills konflikten är löst. Utan denna mekanism riskerar robotarna att blockera varandra.

En ytterligare utmaning är skillnaden mellan animering och verklig körning. I en animering antar systemet ofta ett perfekt symmetriskt beteende: alla robotar antas nå sina noder exakt i tid, och deras rörelser är synkroniserade. I verkligheten är detta sällan fallet. En AMR kan vara försenad, sakta ner, eller behöva justera sin bana på grund av sensordata eller hinder. Det innebär att systemet måste vara robust nog att hantera avvikelser från den ideala modellen och dynamiskt anpassa planeringen när en robot inte är framme vid nästa nod i tid.

Tillsammans gör dessa faktorer att multi‑agent‑planering inte bara handlar om att hitta en rutt, utan om att kontinuerligt koordinera flera robotar i realtid, hantera konflikter och anpassa sig till verkliga förhållanden som inte kan modelleras perfekt i en animering.

# Saker att notera

Programmet har körts med pyton 3.14.

AMR kallas i koden AGV.

För animation dyker inkräktaren upp efter ett x antal iterationer, detta bestäms i _start_digital_pursuit.

För ruttplanering används A*

PBS struktur finns, men den används inte. 

AMR:erna står alltid “på” en nod i grafen.
Positionen uppdateras först när en AMR befinner sig inom 1 dm från nästa nod.
Detta innebär att systemet alltid antar att AMR:erna befinner sig exakt på sin senaste nod, inte på sina exakta koordinater.

# Användning
Koden som utvecklats inom detta projekt används uteslutande för akademiska och forskningsrelaterade syften, med fokus på att utvärdera metoder och möjligheter inom Multi‑Agent Path Finding (MAPF). All kommersiell användning av koden är förbjuden utan uttryckligt tillstånd från projektgruppen som har utvecklat den. 

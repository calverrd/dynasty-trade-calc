D=~/proj_lab/year2_price/raw
for y in $(seq 2012 2024); do for kp in N_ALL N_START N_AUG15 N_MID K_ALL K_START; do k=${kp%_*}; p=${kp#*_}
curl -sL --max-time 60 -A "Mozilla/5.0" "https://api.myfantasyleague.com/$y/export?TYPE=adp&PERIOD=$p&IS_PPR=1&IS_KEEPER=$k&JSON=1" -o $D/${y}_$kp.json
echo "$y $kp $(grep -o '"total[A-Za-z]*":"[0-9]*"' $D/${y}_$kp.json|sort|tr '\n' ' ') $(head -c 60 $D/${y}_$kp.json)"; sleep 1; done; done

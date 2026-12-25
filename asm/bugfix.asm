; もとのゲームにあったバグの修正
DEF ProbeFloor EQU $c566        ; 主人公の下の床をさがす（bc=床の高さ。近くになければ $4000）
DEF KillObj    EQU $2392
; ---- 1. 乱数が一度も更新されない → 毎回の処理で更新する（しゃがみ中のしぐさが出るようになる）
; ---- 4. 画面のすぐ上で生まれたネッキーの弾が消える → 落ちてくる物は消さずに待つ
SECTION "small",ROM0[$1d24]
NutAbove:                       ; a=画面との高さの差の上位（0以外）
  inc a
  jp nz,KillObj                 ; すぐ上でなければ、もとどおり消す
  ld l,$c4
  ld a,[hl]
  or a
  ret nz                        ; 落ちる物は残す（絵は出さない）
  jp KillObj
Random:
  call $1b9d
  ld hl,$c376
  ret
SmallEnd:
; ---- 3. 高い所から落ちると、下に床があってもミスになる
SECTION "deep",ROM0[$044c]
DeepFloor:                      ; 面の底まで床をさがす。あれば bc=床の高さで戻り、なければ CamNone へ
  ld hl,$c607                   ; （スタックの余りが少ないので、なるべく積まない）
  ld a,[hl+]
  ld h,[hl]
  ld l,a
  push hl
.l: ld a,[$c607]
  add $60
  ld [$c607],a
  ld hl,$c608
  jr nc,.k
  inc [hl]
.k: call ProbeFloor
  bit 6,b
  jr nz,.n
  ld a,[$c4ab]
  sub c
  ld a,[$c4ac]
  sbc b
  jr nc,DeepEnd
.n: ld hl,$c608
  ld a,[$c2a2]
  inc a
  cp [hl]
  jr nc,.l
  jr DeepEnd
DeepMainEnd:
SECTION "deepend",ROM0[$0427]
DeepEnd:
  pop hl
  ld a,l
  ld [$c607],a
  ld a,h
  ld [$c608],a
  ret nc
  jp CamNone
DeepTailEnd:
SECTION "cam",ROM0[$3b20]
CamFloor:                       ; カメラ：落ちて画面の下へ行くとき、下に床があれば追いかける
  ld a,[$c60c]
  or a
  jr nz,CamNone
  ld a,[$c60b]
  cp 2
  jr c,CamNone
  ldh a,[$ffab]
  ld c,a
  ld a,[$c607]
  sub c
  ld c,a
  ldh a,[$ffac]
  ld b,a
  ld a,[$c608]
  sbc b
  jr c,CamNone
  jr nz,.d
  ld a,c
  cp $70
  jr c,CamNone
.d: jp DeepFloor
CamNone:
  ldh a,[$ffab]
  add $68
  ld c,a
  ldh a,[$ffac]
  adc 0
  ld b,a
  ret
CamEnd:
; ---- 2. 相棒がいるのにミスになる（最後に立った場所が画面の外だと、相棒を消していた）
SECTION "partner",ROMX[$4ce3],BANK[3]
  ld a,[$c65d]
  or a
  jp z,$4dc2
  ld hl,$c621
  call $2187
  jp $4dce
FallCheck:                      ; カメラが床へ向かっている間は、画面の下に出てもミスにしない
  ld hl,$ffab
  ld c,$b8
  ld a,[$c29d]
  sub [hl]
  ld b,a
  inc l
  ld a,[$c29e]
  sbc [hl]
  jr c,.die
  ret nz
  ld a,b
  cp $40
  ret nc
.die: ld l,$ab
  jp $562d
DuckEnd:                        ; しぐさをやめる瞬間にも、ジャンプの入力を受けつける（1. の続き）
  ld [$c601],a
  jp $7fc8
PartnerEnd:

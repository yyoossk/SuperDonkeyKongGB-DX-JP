; ノーティーと転がる岩（OBJパレット6）の色：背景が白っぽい面では、オレンジがかった茶色にする
DEF Stage   EQU $c29a           ; いまの面の番号
DEF Theme   EQU $dfa0           ; WRAM4：面の番号 → 背景の種類
; バンク$21の$6f00は、起動時に WRAM4 の $df00 へ写されて動く。その後ろの空き（$df20〜$df9f）に置く
SECTION "color",ROMX[$6f20],BANK[$21]
LOAD "color_ram",WRAMX[$df20],BANK[4]
StageColor:                     ; 面に入って、背景の色を読みこむとき（WRAM4）
  ld a,[Stage]
  add LOW(Theme)
  ld l,a
  ld h,HIGH(Theme)
  ld a,[hl]
  ld hl,Brown
  cp $d1                        ; 雪山
  jr z,.w
  cp $d7                        ; がけ（転がる岩）
  jr z,.w
  cp $d9                        ; 白い壁の街
  jr z,.w
  cp $da                        ; 飛行船の中
  jr z,.w
  ld hl,Normal
.w:
  ld c,6*8+2
  ld b,6
.n:
  ld a,c
  ldh [$ff6a],a
  ld d,0
.r:                             ; 書けたか確かめる（画面を描いている間は書けない）
  ld a,[hl]
  ldh [$ff6b],a
  ldh a,[$ff6b]
  cp [hl]
  jr z,.k
  dec d
  jr nz,.r
.k:
  inc hl
  inc c
  dec b
  jr nz,.n
  ld b,$10                      ; もとの処理（$df00）の最初の2命令
  ld hl,$c780
  ret
Brown:
  dw 6|1<<5|0<<10, 19|8<<5|2<<10, 31|21<<5|9<<10
Normal:                         ; もとの色
  dw $14a0,$4acd,$7ffc
ColorEnd:
ENDL

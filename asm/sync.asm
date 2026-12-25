; 倍速モード用：画面の表示中に絵を書きこむ所を、CPUの速さに頼らず
; 「水平帰線に入ったのを確かめてから1タイルずつ」書くように作りかえる
MACRO sync              ; 描画中(モード3)を待ってから水平帰線(モード0)を待つ
.a\@: ldh a,[$ff41]
  rrca
  jr nc,.a\@
.b\@: ldh a,[$ff41]
  rrca
  jr c,.b\@
ENDM
MACRO tile              ; SP から HL へ16バイト
  REPT 8
  pop de
  ld a,e
  ld [hl+],a
  ld a,d
  ld [hl+],a
  ENDR
ENDM
SECTION "a",ROM0[$036d]
  ld hl,$8e40
  ld b,2
A1: sync
  tile
  dec b
  jr nz,A1
  ld hl,$c775
  ld a,[hl+]
  ld h,[hl]
  ld l,a
  ld sp,hl
  ld hl,$8e60
  ld b,2
A2: sync
  tile
  dec b
  jr nz,A2
  jr Done
CLoop: sync
  tile
  ldh a,[$ff9b]
  dec a
  ldh [$ff9b],a
  jr nz,CLoop
  jp $047f
  ds $0435-@,0
Done:
SECTION "c",ROM0[$0449]
  jp CLoop
  ds $047f-@,0
SECTION "sp",ROMX[$482c],BANK[1]     ; 起動時に倍速モードへ（すでに倍速なら何もしない）
  ldh a,[$ff4d]
  rlca
  ret c
  xor a
  ldh [$ffff],a
  ldh [$ff0f],a
  ld a,$30
  ldh [$ff00],a
  ld a,1
  ldh [$ff4d],a
  stop
  ret
SpEnd:

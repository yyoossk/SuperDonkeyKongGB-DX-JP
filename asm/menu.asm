; 追加メニュー：BGMが遅くなる・止まるのを直し、ボタンは押した瞬間だけ1回きくようにする
DEF WaitLY  EQU $40e0           ; 画面の書きかえが終わるのを待つ（1画面に1回）
DEF Sound   EQU $4ecf           ; 音の処理を1回
DEF KeyPrev EQU $dff2           ; WRAM3：前の画面で押していたボタン
DEF KeyNew  EQU $dff3           ; WRAM3：新しく押したボタン（上位4ビット＝十字、下位4ビット＝ボタン）
DEF Active  EQU $dff4           ; WRAM3：メニューを開いている間だけ1
DEF LastDiv EQU $dff5           ; WRAM3：前に見た時計。つづく2バイトは、音を進めてからの時間
DEF Keep    EQU $dff8           ; WRAM3：7バイト。音を進める間、値を置いておく
SECTION "menu",ROMX[$5320],BANK[$29]
ReadKeys:
  ld a,$20
  ldh [$ff00],a
  REPT 4
  ldh a,[$ff00]
  ENDR
  cpl
  and $0f
  swap a
  ld b,a
  ld a,$10
  ldh [$ff00],a
  REPT 8
  ldh a,[$ff00]
  ENDR
  cpl
  and $0f
  or b
  ld b,a
  ld a,$30
  ldh [$ff00],a
  ldh a,[$ff70]
  ld c,a
  ld a,3
  ldh [$ff70],a
  ld a,[KeyPrev]
  cpl
  and b
  ld [KeyNew],a
  ld a,b
  ld [KeyPrev],a
  ld a,c
  ldh [$ff70],a
  ret
Frame:                          ; 1画面に1回：ボタンを読み、音を進める
  call ReadKeys
  call ClockReset
  jp Sound
GetBtn:                         ; 新しく押したボタン（0＝押した。bit0=A 1=B 2=SELECT 3=START）
  push bc
  ldh a,[$ff70]
  ld b,a
  ld a,3
  ldh [$ff70],a
  ld a,[KeyNew]
  cpl
  ld c,a
  ld a,b
  ldh [$ff70],a
  ld a,c
  pop bc
  ret
GetPad:                         ; 新しく押した十字ボタン（bit0=右 1=左 2=上 3=下）
  call GetBtn
  swap a
  ret
MenuEnter:                      ; メニューに入ったとき：押したままのボタンには反応しない
  call ReadKeys
  ld a,3
  ldh [$ff70],a
  xor a
  ld [KeyNew],a
  ldh [$ff70],a
  jp $5060
ListLoop:                       ; ステージリスト
  call WaitLY
  call Frame
  call GetBtn
  bit 1,a
  jp z,$4842                    ; B：メニューへもどる
  call GetPad
  bit 0,a
  jp z,$485a                    ; 右：次のワールド
  bit 1,a
  jp z,$4868                    ; 左：前のワールド
  jr ListLoop
ClockReset:
  ldh a,[$ff70]
  ld b,a
  ld a,3
  ldh [$ff70],a
  ld a,1
  ld hl,Active
  ld [hl+],a
  ldh a,[$ff04]
  ld [hl+],a
  xor a
  ld [hl+],a
  ld [hl],a
  ld a,b
  ldh [$ff70],a
  ret
MenuOpen:                       ; 地図でSELECTを押したとき
  ld a,7
  ldh [$ff4b],a
  jr ClockReset
MenuExit:                       ; 地図へもどったとき
  call WaitLY                   ; ボタンを離すまで待つ（押したままだと、地図でもう一度きいて面に入ってしまう）
  call Frame
  ldh a,[$ff70]
  ld b,a
  ld a,3
  ldh [$ff70],a
  ld a,[KeyPrev]
  ld c,a
  ld a,b
  ldh [$ff70],a
  ld a,c
  or a
  jr nz,MenuExit
  ldh a,[$ff70]
  ld b,a
  ld a,3
  ldh [$ff70],a
  xor a
  ld [Active],a
  ld a,b
  ldh [$ff70],a
  ret
StepE:                          ; 読みこみ中（画面は消えている）：1画面分の時間がたつたびに音を進める
  ld a,e
  jr Step.t
Step:
  ld a,c
.t: and $1f
  jp nz,$5df4
  push bc
  push hl
  ldh a,[$ff70]
  ld b,a
  ld a,3
  ldh [$ff70],a
  ld hl,Active
  ld a,[hl+]
  or a
  jr z,.x
  ldh a,[$ff04]
  ld c,a
  sub [hl]
  ld [hl],c
  inc l
  add [hl]
  ld [hl+],a
  jr nc,.n
  inc [hl]
.n: ld a,[hl-]
  cp 2
  jr c,.x
  jr nz,.s
  ld a,[hl]
  cp $25
  jr c,.x
.s: ld a,[hl]                   ; $225＝1画面分（倍速のとき）
  sub $25
  ld [hl+],a
  ld a,[hl]
  sbc 2
  ld [hl],a
  ld hl,Keep                    ; スタックが浅いので、値は WRAM3 に置いてから音を進める
  ld a,b
  ld [hl+],a
  ld a,e
  ld [hl+],a
  ld a,d
  ld [hl+],a
  pop de
  ld a,e
  ld [hl+],a
  ld a,d
  ld [hl+],a
  pop de
  ld a,e
  ld [hl+],a
  ld [hl],d
  call Sound
  ld a,3
  ldh [$ff70],a
  ld hl,Keep+1
  ld a,[hl+]
  ld e,a
  ld a,[hl+]
  ld d,a
  inc hl
  inc hl
  ld a,[hl+]
  ld c,a
  ld b,[hl]
  ld hl,Keep+3
  ld a,[hl+]
  ld h,[hl]
  ld l,a
  ld a,[Keep]
  ldh [$ff70],a
  jp $5df4
.x: ld a,b
  ldh [$ff70],a
  pop hl
  pop bc
  jp $5df4
MenuEnd:

; ELIZA/CMD -- run the cassette-only "Talking Eliza" (Radio Shack 26-1908,
; Level II SYSTEM tape, 4600H-7C00H, entry 4600H) from a Model I DOS disk.
;
; The program sits on top of DOS memory (4600H-51FFH) and talks to the
; keyboard through ROM 002BH, whose KI device control block (4015H) DOS has
; redirected into its own code.  So: DOS loads the image high (5200H-8800H),
; then this stub, living above the image, turns interrupts off, moves the
; image down to 4600H, restores the low-RAM vectors and DCBs from the ROM's
; own cold-start table, and enters the program exactly as SYSTEM "/" would.
; Needs 32K RAM (the stub runs at 8810H).

DEST    equ     4600h           ; where the tape loads
LEN     equ     3601h           ; 4600H..7C00H inclusive
SRC     equ     5200h           ; first free address under LDOS / TRSDOS

        org     SRC
image:  incbin  'eliza.bin'
        if      $ ne SRC+LEN
        error   'image size'
        endif

        org     8810h
start:  di                      ; DOS's 25 ms heartbeat lives where we copy to
        ld      hl,SRC
        ld      de,DEST
        ld      bc,LEN
        ldir                    ; dest < src: forward copy is overlap-safe
        ld      hl,06d2h        ; ROM cold-start table: RST vectors, KI/DO/PR DCBs
        ld      de,4000h
        ld      bc,0036h
        ldir
        xor     a               ; the ROM then clears 4036H-405CH (keyboard state)
        ld      b,27h
clr:    ld      (de),a
        inc     de
        djnz    clr
        ifdef   TRACE           ; test build only: route every synthesizer
        ld      a,0cdh          ; write through a logger (see below)
        ld      (4875h),a
        ld      hl,vslog
        ld      (4876h),hl
        endif
        jp      DEST            ; Eliza never enables interrupts; leave them off

        ifdef   TRACE
; 4875H was  ld (3FFFH),a .  Do that, then bounce through RETTAB+A so a
; PC-filtered bus trace (trs80gp -tr 9000:90ff) shows the byte as the PC.
vslog:  ld      (3fffh),a
        push    hl
        ld      hl,back
        push    hl
        ld      l,a
        ld      h,high RETTAB
        jp      (hl)
back:   pop     hl
        ret
RETTAB  equ     9000h
        org     RETTAB
        rept    256
        ret
        endm
        endif

        end     start

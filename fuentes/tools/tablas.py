# -*- coding: utf-8 -*-
# Tablas de las dos fuentes de Murder Club (MSX2, Microcabin/Riverhill 1988), transcritas de la VRAM.
# Fuente 1: 248 glifos (00h-F7h) en VRAM D800h. Fuente 2: 256 kanji en VRAM EB7Ch (prefijos F8h-FCh).
# Glifos de 16x10 puntos, 20 bytes por glifo (2 bytes por fila).
F1 = ('0123456789、。・．？！'
      'ABCDEFGHIJKLMNOP'
      'QRSTUVWXYZ：【】『』＆'
      'abcdefghijklmnop'
      'qrstuv～…（）「」点　ーー'  # 4C=点, 4D=espacio, 4E/4F=rayas
      'ぁあぃいぅうぇえぉおかがきぎくぐ'
      'けげこごさざしじすずせぜそぞただ'
      'ちぢっつづてでとどなにぬねのはば'
      'ぱひびぴふぶぷへべぺほぼぽまみむ'
      'めもゃやゅゆょよらりるれろゎわを'
      'んァアィイゥウェエォオカガキギク'
      'グケゲコゴサザシジスズセゼソゾタ'
      'ダチヂッツヅテデトドナニヌネノハ'
      'バパヒビピフブプヘベペホボポマミ'
      'ムメモャヤュユョヨラリルレロヮワ'
      '・ヱヲンヴヵヶー')
assert len(F1) == 248, len(F1)
F2 = ('捜査鑑識課資料室検事取調再開休憩'
      '証拠品提出結果家宅許可逮捕状刑住'
      '部屋供述見問釈放移動中入話外本人'
      '関係者他呼索手掛探行誰続地区商会'
      '医院聖教墓駐車場居間寝書斎客夫婦'
      '受付診察病名前年令職族趣味特技子'
      '格所属団体身迷宮件横領暴邸火盗難'
      '届耳時計元不明死自男性青願紙通帳'
      '契約簿画借息写真民生業血液型夜骨'
      '命保険父親婚新聞社績気犯機凶器抜'
      '切方法例無警進況的空安容疑市信高'
      '価発図加金女用殺定左右記今回使能'
      '態悪化預末大小員多額途物月長作彼'
      '妻弟妹姉兄母被秘実愛主仕乗友害店'
      '両看護現学日才思罪口案内映面週授'
      '帰説若牧師未楽倶')
F2 = F2 + '□' * (256 - len(F2))
assert len(F2) == 256, len(F2)

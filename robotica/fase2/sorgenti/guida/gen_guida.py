import telaio_svg as T
K = 0.082
html = open('guida_fase2_tpl.html').read()
html = html.replace('{{FRONTALE}}', T.frontale(K)).replace('{{LATERALE}}', T.laterale(K)).replace('{{PIANTA}}', T.pianta(K))
open('guida_fase2.html', 'w').write(html)
print('html ok')

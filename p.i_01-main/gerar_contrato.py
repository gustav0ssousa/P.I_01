from fpdf import FPDF

# Cria um PDF simples simulando um contrato real
pdf = FPDF()
pdf.add_page()
pdf.set_font("Arial", size=12)

texto_contrato = """
CONTRATO DE PRESTAÇÃO DE SERVIÇOS TÉCNICOS

Pelo presente instrumento, de um lado a empresa TECH SOLUTIONS S.A., inscrita no CNPJ 12.345.678/0001-90, doravante denominada CONTRATANTE, e de outro lado DEV MASTER LTDA, doravante denominada CONTRATADA.

CLÁUSULA PRIMEIRA - DO OBJETO
O presente contrato tem por objeto a prestação de serviços de desenvolvimento de software e consultoria em Inteligência Artificial.

CLÁUSULA SEGUNDA - DO VALOR
Pelos serviços prestados, a CONTRATANTE pagará à CONTRATADA o valor total de R$ 15.500,00 (quinze mil e quinhentos reais).

CLÁUSULA TERCEIRA - DO FORO
Fica eleito o Foro da Comarca de Goiânia para dirimir quaisquer dúvidas oriundas deste contrato.

E por estarem justos e contratados, assinam o presente.

Goiânia, 26 de Novembro de 2025.
"""

# Escreve no PDF (latin-1 para aceitar acentos)
pdf.multi_cell(0, 10, texto_contrato.encode('latin-1', 'replace').decode('latin-1'))
pdf.output("Contrato_Teste_Juridico.pdf")

print("✅ Arquivo 'Contrato_Teste_Juridico.pdf' gerado com sucesso!")
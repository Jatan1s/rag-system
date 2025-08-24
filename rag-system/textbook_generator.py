from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, Frame, Flowable
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import os
import pygame
import tempfile
from content_manager import ContentManager
from reportlab.graphics.shapes import Drawing, Rect, String

# Initialize pygame for audio
pygame.mixer.init()

class RoundedBox(Flowable):
    def __init__(self, width, height, radius, fillColor, strokeColor=colors.white, strokeWidth=0):
        Flowable.__init__(self)
        self.width = width
        self.height = height
        self.radius = radius
        self.fillColor = fillColor
        self.strokeColor = strokeColor
        self.strokeWidth = strokeWidth
    def draw(self):
        self.canv.setFillColor(self.fillColor)
        self.canv.setStrokeColor(self.strokeColor)
        self.canv.setLineWidth(self.strokeWidth)
        self.canv.roundRect(0, 0, self.width, self.height, self.radius, fill=1, stroke=1)

class TextbookGenerator:
    def __init__(self, output_file="English_Textbook.pdf"):
        self.doc = SimpleDocTemplate(
            output_file,
            pagesize=A4,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36
        )
        self.styles = getSampleStyleSheet()
        self.story = []
        self.content_manager = ContentManager()
        
        # Custom styles with child-friendly fonts and colors
        self.styles.add(ParagraphStyle(
            name='ChapterTitle',
            parent=self.styles['Heading1'],
            fontSize=28,
            spaceAfter=30,
            textColor=colors.HexColor('#FF6B6B'),
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionTitle',
            parent=self.styles['Heading2'],
            fontSize=20,
            spaceAfter=20,
            textColor=colors.HexColor('#4ECDC4'),
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='Content',
            parent=self.styles['Normal'],
            fontSize=14,
            spaceAfter=12,
            leading=16,
            textColor=colors.HexColor('#2C3E50'),
            fontName='Helvetica'
        ))

        self.styles.add(ParagraphStyle(
            name='WorksheetTitle',
            parent=self.styles['Heading2'],
            fontSize=18,
            spaceAfter=15,
            textColor=colors.HexColor('#FF9F1C'),
            fontName='Helvetica-Bold'
        ))

        self.styles.add(ParagraphStyle(
            name='WorksheetContent',
            parent=self.styles['Normal'],
            fontSize=12,
            spaceAfter=10,
            leading=14,
            textColor=colors.HexColor('#2C3E50'),
            fontName='Helvetica'
        ))

        # Custom styles
        self.styles.add(ParagraphStyle(
            name='BigHeader', fontSize=28, alignment=TA_CENTER, textColor=colors.white, fontName='Helvetica-Bold', spaceAfter=10, spaceBefore=10))
        self.styles.add(ParagraphStyle(
            name='SubHeader', fontSize=16, alignment=TA_CENTER, textColor=colors.HexColor('#6C63FF'), fontName='Helvetica-Bold', spaceAfter=8))
        self.styles.add(ParagraphStyle(
            name='ObjectiveBox', fontSize=12, alignment=TA_LEFT, textColor=colors.HexColor('#222'), backColor=colors.HexColor('#E6F4EA'), leftIndent=8, rightIndent=8, spaceBefore=6, spaceAfter=6, leading=16))
        self.styles.add(ParagraphStyle(
            name='BoxTitle', fontSize=13, alignment=TA_LEFT, textColor=colors.HexColor('#2D9C6B'), fontName='Helvetica-Bold', spaceAfter=2))
        self.styles.add(ParagraphStyle(
            name='CustomBullet', fontSize=12, alignment=TA_LEFT, textColor=colors.HexColor('#222'), leftIndent=16, bulletIndent=8, leading=16, spaceAfter=2))

    def add_chapter_title(self, title):
        # Add decorative elements around chapter title
        self.story.append(Paragraph("🌟" * 5, self.styles['ChapterTitle']))
        self.story.append(Paragraph(title, self.styles['ChapterTitle']))
        self.story.append(Paragraph("🌟" * 5, self.styles['ChapterTitle']))
        self.story.append(Spacer(1, 20))

    def add_section(self, icon, title):
        self.story.append(Paragraph(f'{icon} <b>{title}</b>', self.styles['SectionTitle']))
        self.story.append(Spacer(1, 4))

    def add_content(self, text):
        self.story.append(Paragraph(text, self.styles['Content']))
        self.story.append(Spacer(1, 6))

    def add_worksheet(self, title, content):
        self.story.append(PageBreak())
        self.story.append(Paragraph("📝 " + title, self.styles['WorksheetTitle']))
        self.story.append(Spacer(1, 10))
        self.story.append(Paragraph(content, self.styles['WorksheetContent']))
        self.story.append(Spacer(1, 20))

    def add_rounded_header(self, text, subtitle=None):
        # Draw a rounded colored box with white text for chapter header
        self.story.append(Spacer(1, 10))
        self.story.append(RoundedBox(500, 60, 18, colors.HexColor('#6C63FF')))
        self.story.append(Paragraph(f'<b>{text}</b>', self.styles['BigHeader']))
        if subtitle:
            self.story.append(Paragraph(subtitle, self.styles['SubHeader']))
        self.story.append(Spacer(1, 10))

    def add_objectives_box(self, objectives):
        # Add a colored box with a border for objectives
        self.story.append(Spacer(1, 8))
        self.story.append(Paragraph('🎯 <b>Learning Objectives</b>', self.styles['SectionTitle']))
        self.story.append(Spacer(1, 2))
        box = Table([[Paragraph('<b>By the end of this chapter, you will be able to:</b>', self.styles['BoxTitle'])],
                     [Paragraph(objectives, self.styles['ObjectiveBox'])]],
                    style=[
                        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#E6F4EA')),
                        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#2D9C6B')),
                        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#B2DFDB')),
                        ('LEFTPADDING', (0, 0), (-1, -1), 12),
                        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
                        ('TOPPADDING', (0, 0), (-1, -1), 8),
                        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                    ], colWidths=[440])
        self.story.append(box)
        self.story.append(Spacer(1, 12))

    def add_bullet_list(self, items):
        for item in items:
            self.story.append(Paragraph(f'• {item}', self.styles['CustomBullet']))
        self.story.append(Spacer(1, 6))

    def create_alphabet_chart(self):
        # Create a colorful alphabet chart
        alphabet_data = [['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M'],
                        ['N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']]
        
        alphabet_table = Table(alphabet_data, colWidths=[0.5*inch]*13)
        alphabet_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#E0F7FA')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#006064')),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 16),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#80DEEA')),
            ('ROUNDEDCORNERS', [10, 10, 10, 10])
        ]))
        return alphabet_table

    def create_chapter1(self):
        chapter = self.content_manager.get_chapter(1)
        self.add_chapter_title(f"Chapter 1: {chapter['title']}")
        
        for section in chapter['sections']:
            self.add_section('📚', section['title'])
            self.add_content(section['content'])
            
            if section['title'] == 'The English Alphabet':
                self.story.append(self.create_alphabet_chart())
                self.story.append(Spacer(1, 20))

        # Add worksheets
        for worksheet in chapter['worksheets']:
            self.add_worksheet(worksheet['title'], worksheet['content'])

    def create_chapter2(self):
        # Header
        self.add_rounded_header('CHAPTER 2', 'Phonics and Sound Patterns')
        self.add_content('<i>Building the Foundation of Reading and Writing</i>')
        # Learning Objectives
        objectives = '''<ul>
<li>Identify and produce all 44 phonemes (sounds) in English</li>
<li>Recognize short and long vowel sounds</li>
<li>Understand r-controlled vowel patterns</li>
<li>Master consonant blends and digraphs</li>
<li>Recognize diphthongs and silent letters</li>
<li>Apply phonics rules to decode new words</li>
<li>Read and recognize common sight words</li>
</ul>'''
        self.add_objectives_box(objectives)
        # Section: The 44 Sounds of English
        self.add_section('🎵', 'The 44 Sounds of English')
        self.add_content("English has 44 special sounds called <b>phonemes</b>. Each letter or letter group makes a sound. Let's explore them together!")
        self.add_bullet_list([
            'Vowel sounds: a, e, i, o, u (short and long)',
            'Consonant sounds: b, c, d, f, g, h, j, k, l, m, n, p, q, r, s, t, v, w, x, y, z',
            'Digraphs: sh, ch, th, ph, wh',
            'Diphthongs: oi, oy, ou, ow',
            'R-controlled vowels: ar, er, ir, or, ur',
            'Silent letters: knee, write, lamb',
        ])
        # Add more sections and rules as needed...
        self.story.append(PageBreak())

    def build(self):
        self.create_chapter1()
        self.story.append(PageBreak())
        self.create_chapter2()
        # Add more chapters here
        
        self.doc.build(self.story)

if __name__ == "__main__":
    generator = TextbookGenerator()
    generator.build() 
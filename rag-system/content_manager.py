class ContentManager:
    def __init__(self):
        self.chapters = {
            1: {
                'title': 'Alphabet and Sounds',
                'sections': [
                    {
                        'title': 'The English Alphabet',
                        'content': '''
                        🌟 Welcome to the Wonderful World of English! 🌟
                        
                        Let's start our exciting journey with the building blocks of English - the alphabet!
                        The English alphabet has 26 letters, from A to Z. Each letter is like a special friend
                        that helps us create words and tell stories!
                        
                        🎯 Fun Fact: Did you know that the word "alphabet" comes from the first two letters
                        of the Greek alphabet: "alpha" and "beta"?
                        
                        Let's meet our alphabet friends:
                        '''
                    },
                    {
                        'title': 'Vowels and Consonants',
                        'content': '''
                        🎵 Meet the Musical Letters! 🎵
                        
                        In English, we have two types of letters:
                        
                        🌈 Vowels: A, E, I, O, U (and sometimes Y)
                        • These are our musical letters
                        • They can sing long and short songs
                        • They help us make different sounds
                        
                        🎯 Consonants: All other letters
                        • These are our helper letters
                        • They work with vowels to make words
                        • They give words their shape and structure
                        
                        🎮 Let's Play a Game!
                        Can you find all the vowels in these words?
                        • CAT (Answer: A)
                        • DOG (Answer: O)
                        • BIRD (Answer: I)
                        '''
                    }
                ],
                'worksheets': [
                    {
                        'title': 'Worksheet 1: Alphabet Adventure',
                        'content': '''
                        1. Color the vowels red and consonants blue
                        2. Draw a picture for each letter
                        3. Match the letters with their sounds
                        '''
                    },
                    {
                        'title': 'Worksheet 2: Letter Hunt',
                        'content': '''
                        1. Find and circle all vowels in the story
                        2. Write three words that start with each vowel
                        3. Create your own alphabet song
                        '''
                    }
                ]
            },
            2: {
                'title': 'Phonics (Sounding Out Words)',
                'sections': [
                    {
                        'title': 'Introduction to Phonics',
                        'content': '''
                        🎵 Let's Learn Phonics! 🎵
                        
                        Phonics is like a secret code that helps us read and write words. It's the relationship
                        between letters and their sounds. When we learn phonics, we learn how to:
                        
                        • Say the sounds of letters
                        • Blend sounds together to make words
                        • Break words into their sounds
                        
                        🎯 Why is Phonics Important?
                        • It helps us read new words
                        • It makes spelling easier
                        • It builds our reading confidence
                        '''
                    },
                    {
                        'title': 'Short Vowel Sounds',
                        'content': '''
                        🎵 Short Vowel Sounds 🎵
                        
                        Short vowels are quick, snappy sounds. Let's learn them with fun examples:
                        
                        • 'a' as in 'cat' - /æ/
                          Rule: When a vowel is followed by a consonant, it usually makes its short sound
                          Examples: bat, hat, mat, rat
                        
                        • 'e' as in 'bed' - /ɛ/
                          Rule: The short 'e' sound is often found in the middle of words
                          Examples: red, pen, ten, hen
                        
                        • 'i' as in 'sit' - /ɪ/
                          Rule: Short 'i' is common in three-letter words
                          Examples: big, pig, dig, wig
                        
                        • 'o' as in 'hot' - /ɒ/
                          Rule: Short 'o' often appears in words with one syllable
                          Examples: dog, log, fog, jog
                        
                        • 'u' as in 'cup' - /ʌ/
                          Rule: Short 'u' is common in words ending with a consonant
                          Examples: sun, run, fun, bun
                        
                        🎮 Practice Time!
                        Can you read these words?
                        • cat + dog = ?
                        • pen + cup = ?
                        • big + hat = ?
                        '''
                    },
                    {
                        'title': 'Long Vowel Sounds',
                        'content': '''
                        🎵 Long Vowel Sounds 🎵
                        
                        Long vowels say their name! Let's learn the rules:
                        
                        1. Silent 'e' Rule:
                           • When a word ends with 'e', the first vowel says its name
                           • Examples: cake, bike, home, cute
                           • Practice: make, like, hope, use
                        
                        2. Two Vowels Together Rule:
                           • When two vowels go walking, the first one does the talking
                           • Examples: rain, boat, feet, pie
                           • Practice: mail, coat, meet, tie
                        
                        3. Vowel Teams Rule:
                           • Some vowel combinations always make the same sound
                           • Examples: ee (bee), oa (boat), ai (rain)
                           • Practice: see, coat, train
                        
                        🎯 Memory Trick:
                        "When two vowels go walking, the first one does the talking!"
                        
                        🎮 Let's Play!
                        Can you find the long vowel words in this sentence?
                        "The rain made the boat float on the lake."
                        '''
                    },
                    {
                        'title': 'Blending Sounds',
                        'content': '''
                        🎵 Blending Sounds Together 🎵
                        
                        Blending is like mixing colors to make new colors! Let's learn how to blend sounds:
                        
                        1. Start with the first sound
                        2. Add the middle sound
                        3. End with the last sound
                        4. Say them faster and faster until they blend
                        
                        🎯 Examples:
                        • b + a + t = bat
                        • c + a + t = cat
                        • d + o + g = dog
                        
                        🎮 Practice Time!
                        Try blending these sounds:
                        1. s + a + t = ?
                        2. p + i + g = ?
                        3. r + u + n = ?
                        
                        🎯 Tips for Success:
                        • Say each sound clearly
                        • Start slowly
                        • Speed up gradually
                        • Practice every day
                        '''
                    }
                ],
                'worksheets': [
                    {
                        'title': 'Worksheet 1: Vowel Sound Hunt',
                        'content': '''
                        1. Circle all short vowel words in red
                        2. Circle all long vowel words in blue
                        3. Write three words for each vowel sound
                        4. Draw pictures for your words
                        '''
                    },
                    {
                        'title': 'Worksheet 2: Sound Blending Practice',
                        'content': '''
                        1. Blend these sounds: b + a + t = ?
                        2. Write five words with short vowels
                        3. Write five words with long vowels
                        4. Create your own word list
                        '''
                    }
                ]
            },
            3: {
                'title': 'Vocabulary Building',
                'sections': [
                    {
                        'title': 'Naming Words (Nouns)',
                        'content': '''
                        Nouns are words that name people, places, things, or ideas. For example:
                        • People: boy, girl, teacher, doctor
                        • Places: school, park, home, city
                        • Things: book, pen, table, chair
                        • Ideas: love, happiness, freedom
                        '''
                    }
                ]
            }
        }

    def get_chapter(self, chapter_number):
        return self.chapters.get(chapter_number)

    def get_all_chapters(self):
        return self.chapters

    def add_chapter(self, chapter_number, title, sections):
        self.chapters[chapter_number] = {
            'title': title,
            'sections': sections
        }

    def update_section(self, chapter_number, section_index, new_content):
        if chapter_number in self.chapters:
            if 0 <= section_index < len(self.chapters[chapter_number]['sections']):
                self.chapters[chapter_number]['sections'][section_index].update(new_content) 
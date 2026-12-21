//Sean Riddle 12/12/2021
//converts raw transcription of GIME 87 ROM bits to 128 5x8 characters

//each group of 16 columns corresponds to a column of pixels in the characters
//the 16 columns in the group map to the 8 rows of a character and the 8 rows of the next character

using System;
using System.IO;

namespace gimecharset
{
    class Program
    {
        static void Main(string[] args)
        {
            byte[] gimerom = File.ReadAllBytes("gimeraw.bin");
            int numbytes = gimerom.Length;
            int numbits = numbytes * 8;

            byte[] rawbits = new byte[numbits];//array of bits transcribed from ROM
            byte[] font = new byte[128 * 8];//output font, 1 byte per row, 8 rows per char
            byte[] usedbits = new byte[numbits];//to check that each bit is used once
            for (int i = 0; i < numbits; i++)
            {
                usedbits[i] = 0;
            }

            //mapping from row,(character index % 2) to index into each group of 16 columns
            byte[,] subcols = {
                { 0, 4 },
                { 15,11},
                { 1,2 },
                { 14,13 },
                { 6,3 },
                { 9,12 },
                { 7,5 },
                { 8,10 }
           };

            //build array of bits from ROM transcription
            int n = 0;
            foreach (byte byt in gimerom)
            {
                for (int bit = 7; bit >= 0; bit--)
                {
                    rawbits[n++] = (byte)(((1 << bit) & byt) == 0 ? 0 : 1);
                }
            }

            for (int ch = 0; ch < 128; ch++) //128 chars in the font
            {
                for (int r = 0; r < 8; r++)//8 rows in each char
                {
                    byte byt = 0;
                    for (int c = 0; c < 5; c++)//5 columns in each row
                    {
                        int bix = ((int)(ch / 2)) * 80 + c * 16;//calculate bit index in raw ROM for this pixel
                        if (c == 1 || c == 3)
                        {
                            //column numbering reverses each group of 16 columns
                            bix += 15 - subcols[r, ch % 2];
                        }
                        else
                        {
                            bix += subcols[r, ch % 2];
                        }
                        byt = (byte)(2 * byt + rawbits[bix]);//build a byte up from the 5 columns

                        //check to make sure each bit in ROM only used once
                        if (usedbits[bix] != 0)
                        {
                            Console.WriteLine($"bad bit {bix}");
                        }
                        usedbits[bix]++;
                    }
                    font[ch * 8 + r] = byt;//add row to output font
                }
            }
            File.WriteAllBytes("gimecharset.bin", font);

            //output chars in font as ASCII art
            int chrow = 0;
            Console.WriteLine("----------");
            foreach (byte byt in font)
            {
                for (int c = 4; c >= 0; c--)
                {
                    Console.Write((byt & (1 << c)) == 0 ? "  " : "* ");
                }
                Console.WriteLine();
                if (chrow++ == 7)
                {
                    chrow = 0;
                    Console.WriteLine("----------");
                }
            }
            Console.ReadLine();
        }
    }
}

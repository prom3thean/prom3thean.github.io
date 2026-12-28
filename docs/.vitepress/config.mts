import { defineConfig } from 'vitepress'

// https://vitepress.dev/reference/site-config
export default defineConfig(
  {
      title: "Prom3thean",
      description: "Cybersecurity writeups & notes, Practical cybersecurity writeups, penetration testing walkthroughs, CTF challenges, Vulnyx, Hack The Box, HackSmarter, TryHackMe, and hands-on security learning notes",
      sitemap: {
        hostname: 'https://prom3thean.github.io',
      },
      lastUpdated : true ,
      srcDir: 'src',
      base : '/',
      cleanUrls : true ,
      head: [
        // Cloudflare analytics
        [
          'script',
          {
            defer: '',
            src: 'https://static.cloudflareinsights.com/beacon.min.js',
            'data-cf-beacon': '{"token":"34d89ab389d745c89d6826a0020522e8"}'
          }
        ],
        // Google Search Console
        [
          'meta', {
            name : "google-site-verification",
            content : "1VPCXJwriQ1tx1GhzbalS4WEBoZMRDY76xHO-1vwdVU"
          }
        ],
        ['meta', {
          property: 'og:type',
          content: 'website'
        }],

        ['meta', {
          property: 'og:site_name',
          content: 'Prom3thean'
        }],

        // ['meta', {
        //   property: 'og:image',
        //   content: 'https://prom3thean.github.io/og-image.png'
        // }],

        ],
      themeConfig: {
        // https://vitepress.dev/reference/default-theme-config
        nav: [
          { text: 'Home', link: '/' },
          // { text: 'Examples', link: '/markdown-examples' }
        ],
        socialLinks: [
          { icon: 'github', link: 'https://github.com/prom3thean' }
        ],
        search: {
          provider: 'local'
        },
        outline : {
          level : [2,3]
        },
        sidebar: [
          {
            text: 'Writeups',
            collapsed : false,
            items: [
              { 
                text: 'Hack The Box', 
                collapsed : true,
                items : [
                  {
                    text : 'Enigma',
                    link : '/writeups/htb/enigma.md'
                  },
                  {
                    text : 'Cap',
                    link : '/writeups/htb/cap.md'
                  },
                ] 
              },
              { 
                text: 'vulnyx.com', 
                collapsed : true,
                items : [
                  {
                    text : 'War',
                    link : '/writeups/vulnyx/war.md'
                  },
                  {
                    text : 'Store',
                    link : '/writeups/vulnyx/store.md'
                  }
                ]
              },
              {
                text: 'hacksmater.org',
                collapsed : true,
                items: [
                  {
                    text : 'Casino',
                    link : '/writeups/hacksmarter/casino.md'
                  },
                  {
                    text : 'Aftermath',
                    link : '/writeups/hacksmarter/aftermath.md'
                  },
                ]
              },
              {
                text : 'OffSec PG',
                collapsed : true,
                items : [
                    {
                        text: "SoSimple",
                        link: "/writeups/offsecPG/SoSimple"
                    },
                    {
                        text: "BTRSys2.1",
                        link: "/writeups/offsecPG/BTRSys2.1"
                    },

                ]
              }
            ]
          }
        ]
      }
    }

  )
        // footer: {
    //   message: 'Exploring the world of cybersecurity.',
    //   copyright: 'Copyright © 2026'
    // }
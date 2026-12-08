import { defineConfig } from 'vitepress'

// https://vitepress.dev/reference/site-config
export default defineConfig(
  {
      title: "Prom3thean",
      description: "Writeups & Notes",
      srcDir: 'src',
      base : '/',
      cleanUrls : true ,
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
                    text : 'Cap',
                    link : '/writeups/htb/cap.md'
                  }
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
                    text : 'Aftermath',
                    link : '/writeups/hacksmarter/aftermath.md'
                  },
                  {
                    text : 'Casino',
                    link : '/writeups/hacksmarter/casino.md'
                  }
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
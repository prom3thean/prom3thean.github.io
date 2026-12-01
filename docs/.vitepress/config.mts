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
                text: 'Vulnyx.com', 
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
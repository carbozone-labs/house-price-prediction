content = open('static/js/customer.js', encoding='utf-8').read()

old = '''      document.getElementById("tab-predict").scrollIntoView({behavior:"smooth"});'''

new = '''      document.getElementById("tab-profile").scrollIntoView({behavior:"smooth"});'''

content = content.replace(old, new)
open('static/js/customer.js', 'w', encoding='utf-8').write(content)
print('Done!')
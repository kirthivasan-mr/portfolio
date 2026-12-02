// Preserve links from the previous portfolio.
const current = new URLSearchParams(location.search).get('id');
const cases = ['invadr','rightspath','obstacle-detector','mediconnect','smart-notes-ai','digital-library-management'];
const archive = ['offline-malpractice-detection','tin-dog','recipe-generator-using-ai'];
const index = location.protocol === 'file:' ? 'index.html' : '';
const target = cases.includes(current) ? current+'/'+index : index+(archive.includes(current) ? '#'+current : '');
location.replace('en/portfolio/'+target);
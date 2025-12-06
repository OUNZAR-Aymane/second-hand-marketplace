const categorySelect = document.getElementById('category');

function fetchCategories() {
data = fetch(apiUrl,{
    method: 'GET',
}).then(response => response.json()
).then(data => data.forEach(category => {
            const option = document.createElement('option');
            option.value = category.id;
            option.text = category.name;
            categorySelect.appendChild(option);
        }));
};
document.addEventListener('DOMContentLoaded', fetchCategories);



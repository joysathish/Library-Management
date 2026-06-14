frappe.pages['articles'].on_page_load = function(wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: 'Articles',
		single_column: true
	});

	page.main.html(`
		<div class="articles-page">
			<div class="row mb-4">
				<div class="col-md-6">
					<input
						type="text"
						class="form-control"
						id="article-search"
						placeholder="Search by article name, author, ISBN..."
					>
				</div>
			</div>

			<div id="articles-list" class="row"></div>
		</div>
	`);

	load_articles();

	$(document).on("keyup", "#article-search", function() {
		const value = $(this).val().toLowerCase();

		$(".article-card").each(function() {
			const text = $(this).text().toLowerCase();
			$(this).closest(".col-md-4").toggle(text.includes(value));
		});
	});
};

function load_articles() {
	frappe.call({
		method: "frappe.client.get_list",
		args: {
			doctype: "Article",
			fields: [
				"name",
				"article_name",
				"author",
				"isbn",
				"publisher",
				"status",
				"image",
				"description"
			],
			order_by: "creation desc",
			limit_page_length: 100
		},
		callback: function(r) {
			if (r.message) {
				render_articles(r.message);
			}
		}
	});
}

function render_articles(articles) {
	let html = "";

	if (!articles.length) {
		html = `
			<div class="col-12 text-center">
				<h4>No Articles Found</h4>
			</div>
		`;
	} else {
		articles.forEach(article => {

			const image = article.image
				? article.image
				: "/assets/frappe/images/ui-states/empty-image.svg";

			const statusColor =
				article.status === "Available"
					? "green"
					: "orange";

			html += `
				<div class="col-md-4 mb-4">
					<div class="card article-card h-100 shadow-sm">

						<img
							src="${image}"
							class="card-img-top"
							style="
								height:250px;
								object-fit:cover;
								border-bottom:1px solid #d1d8dd;
							"
						>

						<div class="card-body">

							<h4 class="mb-3">
								${article.article_name || article.name}
							</h4>

							<p>
								<strong>Author:</strong>
								${article.author || "-"}
							</p>

							<p>
								<strong>ISBN:</strong>
								${article.isbn || "-"}
							</p>

							<p>
								<strong>Publisher:</strong>
								${article.publisher || "-"}
							</p>

							<p>
								<span class="indicator ${statusColor}">
									${article.status || ""}
								</span>
							</p>

							<div style="max-height:120px;overflow:auto;">
								${article.description || ""}
							</div>

						</div>

					</div>
				</div>
			`;
		});
	}

	$("#articles-list").html(html);
}
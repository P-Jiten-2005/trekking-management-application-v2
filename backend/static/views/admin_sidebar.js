const AdminSidebar = {
  props: ["active"],
  template: `
    <aside class="col-12 col-md-3 col-lg-2">
      <div class="list-group shadow-sm">
        <a href="#/admin-treks" class="list-group-item list-group-item-action" :class="{ active: active === 'treks' }">Treks</a>
        <a href="#/admin-staff" class="list-group-item list-group-item-action" :class="{ active: active === 'staff' }">Staff</a>
      </div>
    </aside>
  `,
};

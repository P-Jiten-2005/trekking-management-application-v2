async function api(path, method = "GET", body) {
  const res = await fetch(path, {
    method,
    headers: { "Content-Type": "application/json", Authorization: "Bearer " + (localStorage.getItem("token") || "") },
    body: body && JSON.stringify(body),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error);
  return data;
}

const views = {
  login: LoginView,
  register: RegisterView,
  home: HomeView,
  "admin-treks": AdminTreksView,
  "admin-staff": AdminStaffView,
  "user-treks": UserTreksView,
  "user-bookings": UserBookingsView,
  "user-dashboard": UserDashboardView,
  "user-profile": UserProfileView,
  "staff-treks": StaffTreksView,
};

Vue.createApp({
  data() {
    return { view: "login", user: JSON.parse(localStorage.getItem("user") || "null") };
  },
  computed: {
    current() {
      return views[this.view];
    },
  },
  created() {
    window.addEventListener("hashchange", this.route);
    this.route();
  },
  methods: {
    // The one place that decides which screen shows (D-021)
    route() {
      let name = location.hash.slice(2);
      if (!this.user) name = name === "register" ? "register" : "login";
      else if (!views[name] || name === "login" || name === "register") name = "home";
      else if (name.startsWith("admin-") && this.user.role !== "admin") name = "home";
      else if (name.startsWith("user-") && this.user.role !== "user") name = "home";
      else if (name.startsWith("staff-") && this.user.role !== "staff") name = "home";
      // A trekker's home is the dashboard
      if (name === "home" && this.user?.role === "user") name = "user-dashboard";
      this.view = name;
    },
    loggedIn({ token, user }) {
      localStorage.setItem("token", token);
      localStorage.setItem("user", JSON.stringify(user));
      this.user = user;
      location.hash = "#/home";
      this.route();
    },
    userUpdated(user) {
      localStorage.setItem("user", JSON.stringify(user));
      this.user = user;
    },
    logout() {
      localStorage.clear();
      this.user = null;
      location.hash = "#/login";
      this.route();
    },
  },
  template: `
    <nav v-if="user" class="navbar bg-white border-bottom sticky-top">
      <div class="container">
        <a class="navbar-brand brand" href="#/home">TrekBase</a>
        <div class="d-flex align-items-center gap-3">
          <span class="small text-muted d-none d-sm-inline">{{ user.name }} <span class="badge rounded-pill text-bg-light text-capitalize">{{ user.role }}</span></span>
          <button class="btn btn-outline-secondary btn-sm" @click="logout">Log out</button>
        </div>
      </div>
    </nav>
    <component :is="current" :user="user" @logged-in="loggedIn" @logout="logout" @user-updated="userUpdated" />
  `,
}).mount("#app");

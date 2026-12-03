# Graph Report - traininghub-backend  (2026-12-03)

## Corpus Check
- 145 files · ~84,942 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 3)

## Summary
- 2695 nodes · 6281 edges · 147 communities (84 shown, 63 thin omitted)
- Extraction: 87% EXTRACTED · 13% INFERRED · 0% AMBIGUOUS · INFERRED: 806 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f46c37ca`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- .create
- training/services.py
- training/tests/test_services.py
- .beacon
- institutes/api/v1/views.py
- institutes/services.py
- .png
- control_panel/api/v1/serializers.py
- users/api/v1/views.py
- InvitationTests
- RegistrationApiTests
- TrainingTestCase
- AdminTrainingViewSet
- viewsets.py
- AdminInstitutesApiTests
- FilterTests
- Institute model
- AdminEnquiryTests
- PortalTrainingSerializer
- institutes app
- SubmitTests
- .as_
- DynamicFieldsModelSerializer
- review_document
- Training
- Role
- enquiries/services.py
- CappedLimitOffsetPaginationTests
- slugify.py
- EnquiryNote
- enquiries-status.md
- Product Requirements Document (PRD)
- OtpApiTests
- InstituteCategoriesTests
- PortalDocumentDownloadView
- SubmitTests
- AdminApiTests
- common/validators.py
- AdminTrainingSerializer
- notify() service (notification.services.notify)
- .url
- DocumentTests
- test_locations.py
- training/models.py
- CategoryConstraintTests
- create_admin
- settings/base.py
- AppKeyPermissionTests
- LoadLocationsTests
- PublicInstituteApiTests
- PortalTestCase
- Notification
- PortalEnquiryViewSet
- AdminInstituteSerializer
- analytics/api/v1/views.py
- test_api_admin.py
- RegistrationTests
- EnquiryConstraintTests
- PublicTrainingDetailSerializer
- AdminTrainingsFeaturedAndReviewApiTests
- Notification event registry (registry.EVENTS)
- EnquiryEventTests
- notify
- AdminCategoryApiTests
- Enquiry model (apps/enquiries)
- InstituteProfileSerializer
- users/services.py
- Category
- load_locations.py
- notification/services.py
- AdminInstituteViewSet
- training app
- InvitationTests
- purge_old
- EnquiryCreateSerializer
- PortalTestCase
- InstituteTrainingModesTests
- ActionRequiredTests
- LocationModelTests
- LocationTests
- add_location
- NotificationApiTests
- analytics/services.py
- institutes/models.py
- ReportSelectorTests
- User
- EnforcedEndpointTests
- InstituteAdminSiteTests
- AcceptInvitationSerializer
- UserConstraintTests
- percent
- app_key/tests.py
- AdminSerializer
- InstituteConstraintTests
- InstituteReviewEventTests
- EditTests
- PasswordChangeSerializer
- AdminEnquiryFilter
- is_valid_key
- GalleryTests
- SocialLinkTests
- Enquiry
- control_panel/api/v1/views.py
- ActiveAccountJWTAuthentication
- validate_phone_number
- common/api/v1/views.py
- PublicTrainingViewSet
- PrivateStorage
- institutes/api/v1/serializers.py
- NormalizedEmailSerializer
- AuthApiTests
- BreakdownTests
- 8. Open questions
- PublicInstituteViewSet
- InstituteContact
- Dependency: Django 5.2.4
- Dependency: django-q2 1.8.0
- Dependency: django-redis 6.0.0
- Dependency: djangorestframework 3.16.0
- Dev extras: debug toolbar, django-extensions, ipdb, ipython, fabric3, pylint
- TrainingHub Backend System Design (DRAFT v0.6)
- InstituteCoverSerializer
- LocationApiTests
- StatusChangeTests
- helpers.py
- TrainingViewDaily
- InstituteDocumentSerializer
- DistributedKeyAuthentication
- TrainingConstraintTests
- AdminInstituteListSerializer
- UserManager
- delete_training
- AppKeyModelTests
- TrendTests
- common/signals.py
- Location
- StatusApiTests
- v1/selectors.py
- LocationSerializer
- resubmit
- claim
- Command

## God Nodes (most connected - your core abstractions)
1. `Training` - 97 edges
2. `InstituteStatus` - 67 edges
3. `Institute` - 67 edges
4. `TrainingStatus` - 64 edges
5. `Enquiry` - 62 edges
6. `AdminInstitutesApiTests` - 52 edges
7. `RegistrationApiTests` - 49 edges
8. `Role` - 48 edges
9. `DynamicFieldsModelSerializer` - 40 edges
10. `BaseModel` - 38 edges

## Surprising Connections (you probably didn't know these)
- `Decision: PAN/VAT number unique, nine digits, contact telephone optional` --references--> `validate_pan_vat_number()`  [EXTRACTED]
  docs/System Design.md → apps/common/validators.py
- `2.1 Data (`apps/enquiries/models.py`)` --references--> `Enquiry`  [INFERRED]
  docs/enquiries-status.md → apps/enquiries/models.py
- `2.2 Rules (`apps/enquiries/services.py`)` --references--> `submit_enquiry()`  [INFERRED]
  docs/enquiries-status.md → apps/enquiries/services.py
- `2.2 Rules (`apps/enquiries/services.py`)` --references--> `change_status()`  [INFERRED]
  docs/enquiries-status.md → apps/enquiries/services.py
- `4.3 Backend work not done` --references--> `change_status()`  [INFERRED]
  docs/enquiries-status.md → apps/enquiries/services.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Enquiry milestone alerting: submit/convert services fire thresholds recorded once in the dedupe table** — docs_system_design_submit_enquiry, docs_system_design_change_status, docs_system_design_event_milestone, docs_system_design_notification_milestones, docs_system_design_notificationdedupe, docs_system_design_seats [EXTRACTED 1.00]
- **Notification dispatch pipeline: notify() looks up the registry, writes rows, queues email after commit** — docs_system_design_notify_service, docs_system_design_event_registry, docs_system_design_notification_model, docs_system_design_notificationdedupe, docs_system_design_notification_email_task, docs_system_design_savepoint_isolation [EXTRACTED 1.00]
- **Domain apps that call notify() and resolve their own recipients** — docs_system_design_users_app, docs_system_design_institutes_app, docs_system_design_training_app, docs_system_design_enquiries_app, docs_system_design_notify_service, docs_system_design_recipient_resolution [EXTRACTED 1.00]

## Communities (147 total, 63 thin omitted)

### Community 0 - ".create"
Cohesion: 0.05
Nodes (10): ActionQueryCountTests, AdminApiTests, CoverTests, LifecycleTests, PortalCreateTests, PortalEditTests, PortalPermissionTests, PortalTestCase (+2 more)

### Community 1 - "training/services.py"
Cohesion: 0.07
Nodes (37): replace_faqs(), TrainingReviewEventTests, TrainingMode, TrainingStatus, TrainingDetail, Meta, admin_counts(), annotate_category_training_count() (+29 more)

### Community 2 - "training/tests/test_services.py"
Cohesion: 0.09
Nodes (11): duration_q(), prefix_query(), TrainingFilter, Meta, DurationBucket, StartBucket, TrainingLevel, TrainingShift (+3 more)

### Community 3 - ".beacon"
Cohesion: 0.08
Nodes (10): record_view(), AccessTests, BeaconTestCase, ClientAddressTests, CountingTests, NoIdentityTests, ThrottleTests, ValidationTests (+2 more)

### Community 4 - "institutes/api/v1/views.py"
Cohesion: 0.09
Nodes (14): GalleryReorderSerializer, InstituteActionRequiredSerializer, InstituteSummarySerializer, InstituteActionRequiredView, InstituteSummaryView, PortalDocumentViewSet, PortalGalleryViewSet, PortalInvitationViewSet (+6 more)

### Community 5 - "institutes/services.py"
Cohesion: 0.09
Nodes (33): InstituteStatus, Institute, Meta, InstituteGalleryImage, Meta, InstituteLocation, Meta, InstituteStatusLog (+25 more)

### Community 7 - "control_panel/api/v1/serializers.py"
Cohesion: 0.09
Nodes (21): AdminInstituteFilter, Meta, AdminTrainingFilter, Meta, ChoiceInFilter, AdminDocumentSerializer, Meta, AdminTrainingListSerializer (+13 more)

### Community 8 - "users/api/v1/views.py"
Cohesion: 0.07
Nodes (12): IdentityScopedRateThrottle, ActionAPIView, RegisterSendOTPView, RegisterVerifyOTPView, LoginSerializer, SendOTPSerializer, VerifyOTPSerializer, LoginView (+4 more)

### Community 9 - "InvitationTests"
Cohesion: 0.09
Nodes (4): send_invitation_email(), InvitationTests, LocationTests, RegistrationOtpServiceTests

### Community 10 - "RegistrationApiTests"
Cohesion: 0.09
Nodes (3): SeatRaceTests, convert(), RegistrationApiTests

### Community 11 - "TrainingTestCase"
Cohesion: 0.09
Nodes (6): CreateTests, ExpiryTests, ReviewTests, SubmitTests, TrainingTestCase, TransitionTableTests

### Community 12 - "AdminTrainingViewSet"
Cohesion: 0.12
Nodes (4): DynamicFieldsSerializer, AdminTrainingFeaturedSerializer, ReasonSerializer, AdminTrainingViewSet

### Community 13 - "viewsets.py"
Cohesion: 0.13
Nodes (20): BaseViewSet, CreateListDestroyViewSet, CreateListRetrieveUpdateViewSet, CreateListUpdateDestroyViewSet, CreateListUpdateViewSet, CreateListViewSet, CreateRetrieveUpdateViewSet, CreateRetrieveViewSet (+12 more)

### Community 15 - "FilterTests"
Cohesion: 0.08
Nodes (9): DetailTests, FilterOptionTests, FilterTests, PublicTrainingTestCase, QueryCountTests, SearchTests, ShiftsAreShownTests, titles() (+1 more)

### Community 16 - "Institute model"
Cohesion: 0.12
Nodes (24): Category (two-level tree), common app (shared base classes and reference data), Core entities (section 3), Institute model, Entity: InstituteCEO, Entity: InstituteContact, Entity: InstituteGalleryImage, Entity: InstituteLocation (office) (+16 more)

### Community 17 - "AdminEnquiryTests"
Cohesion: 0.07
Nodes (3): AdminDashboardSummaryTests, AdminEnquiryTests, ControlPanelRoutesTests

### Community 18 - "PortalTrainingSerializer"
Cohesion: 0.11
Nodes (7): CoverSerializer, PortalTrainingSerializer, Meta, PortalTrainingViewSet, transition(), run(), with_content()

### Community 19 - "institutes app"
Cohesion: 0.12
Nodes (26): Dashboard analytics gap (needs analytics app and view counting), admin/dashboard/summary/ endpoint, admin/enquiries/ read-only monitor, analytics app (planned), Admin audience (Super Admin plus holders of matching manage_* permission, in-app only), Event admin.document_reuploaded, Event admin.institute_verification, Event admin.training_review (+18 more)

### Community 20 - "SubmitTests"
Cohesion: 0.09
Nodes (6): ChangeStatusTests, NoteTests, ServiceTestCase, submit(), SubmitTests, SummaryTests

### Community 21 - ".as_"
Cohesion: 0.08
Nodes (4): CEOTests, ContactTests, ProfileTests, StaffTests

### Community 22 - "DynamicFieldsModelSerializer"
Cohesion: 0.22
Nodes (3): DynamicFieldsModelSerializer, NotificationSerializer, Meta

### Community 24 - "Training"
Cohesion: 0.10
Nodes (14): DurationUnit, Training, Meta, annotate_institute_public_categories(), annotate_institute_public_counts(), annotate_institute_public_training_modes(), _build_search_vector(), refresh_search_vector() (+6 more)

### Community 26 - "enquiries/services.py"
Cohesion: 0.13
Nodes (16): EnquiryType, _check_converted_milestone(), _check_intake_milestones(), _claim_phone_slot(), counts(), _fire_highest(), _is_open_duplicate(), _milestone_counts() (+8 more)

### Community 27 - "CappedLimitOffsetPaginationTests"
Cohesion: 0.17
Nodes (3): CappedLimitOffsetPagination, CappedLimitOffsetPaginationTests, limit_for()

### Community 29 - "EnquiryNote"
Cohesion: 0.13
Nodes (11): EnquiryNoteSerializer, Meta, PortalEnquiryNoteView, EnquiryNote, Meta, add_note(), 2.1 Data (`apps/enquiries/models.py`), 2.2 Rules (`apps/enquiries/services.py`) (+3 more)

### Community 30 - "enquiries-status.md"
Cohesion: 0.10
Nodes (25): 1. In short, 3. Where the build differs from the prototype, 4.1 Before it works end to end, 4.2 Frontend changes against the prototype, 4.3 Backend work not done, 4.4 Risks and limits to know about, 4.5 Questions still open (numbers as in `docs/System Design.md`, section 8), 4. What needs changes (+17 more)

### Community 31 - "Product Requirements Document (PRD)"
Cohesion: 0.15
Nodes (16): Phase 2: Application (approve/reject/capacity) and learners, Categories: two-level tree with icon and hue, training uses a leaf, My enquiries: browser device token, last 90 days, Open question: do institutes keep enquiries after 90 days, Reviews and ratings out of MVP, Training duration (value + unit, derived weeks) and weekly class slots, Entity: TrainingSession (weekly slot), Workflow: enquiry (planned) (+8 more)

### Community 33 - "InstituteCategoriesTests"
Cohesion: 0.21
Nodes (4): entry(), InstituteCategoriesQueryTests, InstituteCategoriesTests, top_level()

### Community 35 - "SubmitTests"
Cohesion: 0.14
Nodes (4): NoVisitorIdentityTests, PublicTestCase, SubmitTests, ThrottleTests

### Community 37 - "common/validators.py"
Cohesion: 0.15
Nodes (9): combine_date_parts(), get_today(), validate_attachment(), validate_coded_phone_number(), validate_dob(), validate_future_datetime(), validate_is_future_datetime(), validate_otp() (+1 more)

### Community 38 - "AdminTrainingSerializer"
Cohesion: 0.22
Nodes (3): AdminTrainingSerializer, Meta, TrainingContentFields

### Community 39 - "notify() service (notification.services.notify)"
Cohesion: 0.12
Nodes (22): Claim: qcluster is not needed for enquiries, users.services.admins_with_permission, control_panel app (admin API under admin/), users.services.create_admin, Event admin.account_created (note to change initial password), admin/institutes/{slug}/activity/ timeline, notification app (apps/notification), Notification email task (django-q2, one per row) (+14 more)

### Community 40 - ".url"
Cohesion: 0.10
Nodes (5): AccessTests, DetailTests, ListTests, NoteTests, PortalTestCase

### Community 42 - "test_locations.py"
Cohesion: 0.38
Nodes (3): active_municipalities(), LocationLevel, MunicipalityType

### Community 43 - "training/models.py"
Cohesion: 0.07
Nodes (23): LocationInputSerializer, BaseModel, Meta, SlugModel, Meta, FAQ, Meta, LearningOutcomeSerializer (+15 more)

### Community 44 - "CategoryConstraintTests"
Cohesion: 0.13
Nodes (3): CategoryConstraintTests, CategoryServiceTests, LoadCategoriesTests

### Community 45 - "create_admin"
Cohesion: 0.12
Nodes (5): change_password(), create_admin(), _set_permissions(), update_admin(), AdminApiTests

### Community 48 - "LoadLocationsTests"
Cohesion: 0.29
Nodes (3): level_counts(), load(), LoadLocationsTests

### Community 50 - "PortalTestCase"
Cohesion: 0.07
Nodes (8): AccessTests, IsolationTests, PeriodsTests, PortalTestCase, QueryCountTests, SummaryTests, TrainingTableTests, TrendTests

### Community 51 - "Notification"
Cohesion: 0.20
Nodes (6): NotificationViewset, Notification, Meta, mark_all_read(), mark_read(), unread_count()

### Community 53 - "PortalEnquiryViewSet"
Cohesion: 0.20
Nodes (3): PortalEnquirySerializer, Meta, PortalEnquiryViewSet

### Community 54 - "AdminInstituteSerializer"
Cohesion: 0.11
Nodes (9): AdminInstituteSerializer, Meta, InstituteCEOSerializer, Meta, InstituteLocationSerializer, Meta, InstituteSocialLinkSerializer, Meta (+1 more)

### Community 55 - "analytics/api/v1/views.py"
Cohesion: 0.11
Nodes (21): BreakdownQuerySerializer, BreakdownRowSerializer, BreakdownSerializer, PeriodOptionsSerializer, PeriodSerializer, PortalSummarySerializer, StatusShareSerializer, TrainingViewSerializer (+13 more)

### Community 56 - "test_api_admin.py"
Cohesion: 0.11
Nodes (7): AccessTests, AdminReportTestCase, EnquiryListPeriodTests, InstituteTableTests, PeriodsTests, QueryCountTests, SummaryTests

### Community 57 - "RegistrationTests"
Cohesion: 0.09
Nodes (3): RegistrationOtpApiTests, RegistrationTests, get_otp()

### Community 59 - "PublicTrainingDetailSerializer"
Cohesion: 0.10
Nodes (8): FAQSerializer, Meta, duration_text(), format_class_days(), PublicTrainingDetailSerializer, Meta, PublicTrainingListSerializer, Meta

### Community 61 - "Notification event registry (registry.EVENTS)"
Cohesion: 0.24
Nodes (11): Update 2026-11-20: enquiry events now notify institute staff, Institute staff audience (owner and staff, in-app and email), Event document.rejected, Event enquiry.converted (other staff only), Event enquiry.new (plain enquiry or interest), Events institute.approved/.rejected/.info_requested/.suspended/.reinstated, Events milestone.enquiries/.interest/.converted, Notification event registry (registry.EVENTS) (+3 more)

### Community 63 - "notify"
Cohesion: 0.18
Nodes (3): Event, notify(), NotifyTests

### Community 65 - "Enquiry model (apps/enquiries)"
Cohesion: 0.24
Nodes (14): Changing the status rules (change_status), EnquiryNote, Seat check on submit does not lock the training, Enquiry statuses, types and preferred time, enquiries.services.change_status, enquiries app, Enquiry model (apps/enquiries), Enquiry statuses (seven, any to any) (+6 more)

### Community 66 - "InstituteProfileSerializer"
Cohesion: 0.15
Nodes (5): InstituteProfileSerializer, Meta, InstituteProfileView, PortalContactView, ResubmitView

### Community 67 - "users/services.py"
Cohesion: 0.07
Nodes (20): TooManyRequests, register(), OTPPurpose, admins_with_permission(), consume_otp(), normalize_email(), _otp_keys(), _revoke_refresh_tokens() (+12 more)

### Community 68 - "Category"
Cohesion: 0.14
Nodes (11): Category, Meta, _check_parent(), create_category(), update_category(), AdminCategoryFilter, Meta, AdminCategorySerializer (+3 more)

### Community 70 - "notification/services.py"
Cohesion: 0.18
Nodes (5): Channel, send(), NotificationDedupe, Meta, send_notification_email()

### Community 71 - "AdminInstituteViewSet"
Cohesion: 0.18
Nodes (3): AdminInstituteViewSet, _locations_queryset(), _trainings_count()

### Community 72 - "training app"
Cohesion: 0.29
Nodes (10): registration_open_q change in training/services.py, expire_trainings daily job, Training.is_featured flag and set_featured, training.services.registration_open_q, training app, Training expiry: daily expire_trainings job sets EXPIRED after end_date, training.services approve / reject / request_changes, Training status workflow (DRAFT to EXPIRED) (+2 more)

### Community 74 - "purge_old"
Cohesion: 0.18
Nodes (4): Command, purge_old(), purge_notifications(), PurgeTests

### Community 75 - "EnquiryCreateSerializer"
Cohesion: 0.14
Nodes (6): EnquiryCreateSerializer, Meta, VisitorEnquirySerializer, Meta, EnquiryCreateView, VisitorViewTests

### Community 76 - "PortalTestCase"
Cohesion: 0.10
Nodes (5): EndToEndTests, PermissionMatrixTests, PortalTestCase, ResubmitTests, SummaryTests

### Community 83 - "analytics/services.py"
Cohesion: 0.13
Nodes (9): ReportPeriod, TrendInterval, buckets(), day_bounds(), period_range(), week_windows(), BucketTests, DayBoundsTests (+1 more)

### Community 84 - "institutes/models.py"
Cohesion: 0.12
Nodes (17): _owner_prefetch(), InvitationSerializer, Meta, InvitationStatus, MemberRole, InstituteInvitation, Meta, InstituteMember (+9 more)

### Community 85 - "ReportSelectorTests"
Cohesion: 0.12
Nodes (7): admin_summary(), breakdown(), enquiry_trend(), institute_conversion(), noon(), ReportSelectorTests, admin_counts()

### Community 89 - "AcceptInvitationSerializer"
Cohesion: 0.29
Nodes (3): AcceptInvitationSerializer, AcceptInvitationView, RegisterView

### Community 91 - "percent"
Cohesion: 0.14
Nodes (5): PortalTrainingRowSerializer, PortalTrainingsView, change_percent(), percent(), PercentTests

### Community 93 - "AdminSerializer"
Cohesion: 0.17
Nodes (5): AdminSerializer, Meta, ProfileSerializer, Meta, MeView

### Community 97 - "PasswordChangeSerializer"
Cohesion: 0.15
Nodes (5): PasswordChangeSerializer, UpdateStatusSerializer, Meta, PasswordChangeView, UserStatusView

### Community 98 - "AdminEnquiryFilter"
Cohesion: 0.17
Nodes (5): AdminEnquiryFilter, Meta, AdminEnquiryListSerializer, Meta, AdminEnquiryViewSet

### Community 99 - "is_valid_key"
Cohesion: 0.20
Nodes (5): _cache_key(), forget_key(), is_valid_key(), parse_app_key(), forget_deleted_key()

### Community 102 - "Enquiry"
Cohesion: 0.13
Nodes (12): _per_training(), training_table(), PortalEnquiryFilter, Meta, NepalMobileField, PortalEnquiryListSerializer, Meta, EnquiryStatus (+4 more)

### Community 103 - "control_panel/api/v1/views.py"
Cohesion: 0.06
Nodes (21): AdminDashboardSummarySerializer, AdminInstituteConversionSerializer, AdminReportSummarySerializer, AdminDashboardSummaryView, AdminDocumentDownloadView, AdminReportBreakdownView, AdminReportInstitutesView, AdminReportPeriodsView (+13 more)

### Community 105 - "validate_phone_number"
Cohesion: 0.29
Nodes (4): ValidatePanVatNumberTests, ValidatePhoneNumberTests, validate_pan_vat_number(), validate_phone_number()

### Community 106 - "common/api/v1/views.py"
Cohesion: 0.21
Nodes (4): build_category_tree(), build_tree(), CategoryTreeView, LocationTreeView

### Community 107 - "PublicTrainingViewSet"
Cohesion: 0.24
Nodes (3): as_options(), PublicTrainingViewSet, annotate_institute_training_count()

### Community 109 - "institutes/api/v1/serializers.py"
Cohesion: 0.07
Nodes (17): EnquiryCountsSerializer, GalleryImageSerializer, Meta, InstituteContactSerializer, Meta, InstituteRegistrationSerializer, Meta, StaffSerializer (+9 more)

### Community 110 - "NormalizedEmailSerializer"
Cohesion: 0.18
Nodes (3): NormalizedEmailSerializer, RegistrationOTPSerializer, RegistrationOTPVerifySerializer

### Community 113 - "8. Open questions"
Cohesion: 0.20
Nodes (12): 4.5 Questions still open (1, 8, 14), Availability: seats minus CONVERTED enquiries above zero, Auth: email + password, JWT RS256 via simplejwt, 8. Open questions, Open question 1: enquiry retention, Open question: how an admin's password is reset, Open question: PRD 'Instructor Name' search has no field, Open question: endpoint that consumes a verified password-reset code (+4 more)

### Community 115 - "PublicInstituteViewSet"
Cohesion: 0.22
Nodes (5): PublicInstituteDetailSerializer, Meta, PublicInstituteListSerializer, Meta, PublicInstituteViewSet

### Community 116 - "InstituteContact"
Cohesion: 0.20
Nodes (4): InstituteCEO, InstituteContact, annotate_profile_completion(), _at_least()

### Community 123 - "TrainingHub Backend System Design (DRAFT v0.6)"
Cohesion: 0.14
Nodes (9): Audit trail gap (change_status takes by, TODO(audit)), TrainingHub Backend System Design (DRAFT v0.6), Django apps and their state (section 2), AuditLog (proposed, not built), Decision log (answered questions), Decisions made (section 1), Non-functional requirements (section 6), 3.8 Notifications (built) (+1 more)

### Community 124 - "InstituteCoverSerializer"
Cohesion: 0.25
Nodes (3): InstituteCoverSerializer, Meta, PortalCoverView

### Community 127 - "helpers.py"
Cohesion: 0.10
Nodes (9): InstituteExperienceTests, _duration(), get_upload_path(), get_uuid_filename(), institute_experience(), membership_duration(), nested_getattr(), set_instance_fields() (+1 more)

### Community 128 - "TrainingViewDaily"
Cohesion: 0.25
Nodes (4): TrainingViewDaily, Meta, portal_summary(), total_page_views()

### Community 129 - "InstituteDocumentSerializer"
Cohesion: 0.25
Nodes (3): InstituteDocumentSerializer, Meta, reupload_document()

### Community 135 - "delete_training"
Cohesion: 0.22
Nodes (4): DeleteTrainingTests, delete_training(), registration_open_q(), 2.4 Changes outside the new app

### Community 139 - "Location"
Cohesion: 0.17
Nodes (6): LocationFilter, Meta, LocationViewSet, Command, Location, Meta

## Ambiguous Edges - Review These
- `Decision: hybrid mode dropped (2026-10-13)` → `PRD training modes: Physical, Online, Hybrid`  [AMBIGUOUS]
  docs/Training for Merojob (PRD).md · relation: conceptually_related_to
- `PRD institute locations (several, one main office)` → `Training venue: exactly one TrainingLocation, independent of institute offices`  [AMBIGUOUS]
  docs/Training for Merojob (PRD).md · relation: conceptually_related_to
- `admin/enquiries/ read-only monitor` → `Admin enquiries monitor listed as not built`  [AMBIGUOUS]
  docs/enquiries-status.md · relation: conceptually_related_to
- `Claim: qcluster is not needed for enquiries` → `Notification email task (django-q2, one per row)`  [AMBIGUOUS]
  docs/enquiries-status.md · relation: conceptually_related_to

## Knowledge Gaps
- **23 isolated node(s):** `Search: PostgreSQL full-text, simple config, word-prefix match`, `Dependency: djangorestframework-simplejwt 5.5.1 (with PyJWT crypto)`, `Dependency: Django 5.2.4`, `Dependency: django-q2 1.8.0`, `Dependency: django-redis 6.0.0` (+18 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 888 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **63 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Enquiry` connect `Enquiry` to `institutes/api/v1/views.py`, `institutes/services.py`, `control_panel/api/v1/serializers.py`, `RegistrationApiTests`, `AdminEnquiryTests`, `SubmitTests`, `Training`, `Role`, `enquiries/services.py`, `EnquiryNote`, `SubmitTests`, `.url`, `training/models.py`, `PortalEnquiryViewSet`, `analytics/api/v1/views.py`, `EnquiryConstraintTests`, `EnquiryEventTests`, `EnquiryCreateSerializer`, `ReportSelectorTests`, `AdminEnquiryFilter`, `control_panel/api/v1/views.py`?**
  _High betweenness centrality (0.089) - this node is a cross-community bridge._
- **Are the 64 inferred relationships involving `Training` (e.g. with `TrainingViewSerializer` and `TrainingViewDaily`) actually correct?**
  _`Training` has 64 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Search: PostgreSQL full-text, simple config, word-prefix match`, `Dependency: djangorestframework-simplejwt 5.5.1 (with PyJWT crypto)`, `Dependency: Django 5.2.4` to the rest of the system?**
  _23 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `.create` be split into smaller, more focused modules?**
  _Cohesion score 0.0504828797190518 - nodes in this community are weakly interconnected._
- **Why does `Training` connect `Training` to `TrainingViewDaily`, `training/services.py`, `training/tests/test_services.py`, `.create`, `institutes/api/v1/views.py`, `institutes/services.py`, `TrainingConstraintTests`, `control_panel/api/v1/serializers.py`, `delete_training`, `TrainingTestCase`, `AdminTrainingViewSet`, `v1/selectors.py`, `AdminInstitutesApiTests`, `FilterTests`, `AdminEnquiryTests`, `PortalTrainingSerializer`, `SubmitTests`, `Role`, `enquiries/services.py`, `AdminTrainingSerializer`, `training/models.py`, `analytics/api/v1/views.py`, `PublicTrainingDetailSerializer`, `AdminTrainingsFeaturedAndReviewApiTests`, `EnquiryEventTests`, `Category`, `AdminInstituteViewSet`, `EnquiryCreateSerializer`, `EditTests`, `Enquiry`, `control_panel/api/v1/views.py`, `PublicTrainingViewSet`?**
  _High betweenness centrality (0.086) - this node is a cross-community bridge._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Decision: hybrid mode dropped (2026-10-13)` and `PRD training modes: Physical, Online, Hybrid`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `PRD institute locations (several, one main office)` and `Training venue: exactly one TrainingLocation, independent of institute offices`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
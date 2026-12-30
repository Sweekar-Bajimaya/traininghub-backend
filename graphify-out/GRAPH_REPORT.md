# Graph Report - traininghub-backend  (2026-12-30)

## Corpus Check
- 147 files · ~90,755 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 3)

## Summary
- 2876 nodes · 6828 edges · 162 communities (92 shown, 70 thin omitted)
- Extraction: 87% EXTRACTED · 13% INFERRED · 0% AMBIGUOUS · INFERRED: 886 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0fda5fd8`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- .create
- update_training
- training/models.py
- .beacon
- institutes/api/v1/views.py
- institutes/services.py
- .png
- AdminTrainingSerializer
- ActionAPIView
- InvitationTests
- RegistrationApiTests
- EditTests
- AdminTrainingViewSet
- viewsets.py
- AdminInstitutesApiTests
- FilterTests
- training app
- AdminReviewQueueTests
- PortalTrainingViewSet
- institutes app
- SubmitTests
- .as_
- RegistrationTests
- Institute
- Training
- institutes/models.py
- Enquiry
- CappedLimitOffsetPaginationTests
- SlugModel
- PortalEnquiryNoteView
- enquiries-status.md
- 8. Open questions
- OtpApiTests
- InstituteCategoriesTests
- control_panel/services.py
- SubmitTests
- AdminApiTests
- common/validators.py
- period_range
- notify() service (notification.services.notify)
- .url
- DocumentTests
- common/signals.py
- training/api/v1/serializers.py
- CategoryConstraintTests
- AdminApiTests
- settings/base.py
- app_key/tests.py
- LoadLocationsTests
- PublicInstituteApiTests
- PortalTestCase
- NotificationViewset
- enquiries/api/v1/views.py
- DynamicFieldsModelSerializer
- analytics/api/v1/views.py
- AdminReportTestCase
- RegistrationOtpApiTests
- EnquiryConstraintTests
- PublicTrainingDetailSerializer
- AdminTrainingsFeaturedAndReviewApiTests
- Notification event registry (registry.EVENTS)
- EnquiryEventTests
- notify
- AdminCategoryApiTests
- Enquiry model (apps/enquiries)
- InstituteProfileSerializer
- OTPPurpose
- BaseModel
- load_locations.py
- NotificationDedupe
- AdminInstituteViewSet
- TooManyRequests
- InvitationTests
- purge_old
- PublicTrainingViewSet
- PortalTestCase
- InstituteTrainingModesTests
- ActionRequiredTests
- send_otp
- LocationTests
- InstituteCEO
- NotificationApiTests
- enquiries/tests/test_services.py
- StaffTests
- ReportSelectorTests
- Role
- training/services.py
- InstituteAdminSiteTests
- InstituteSummaryView
- UserConstraintTests
- percent
- TrainingStatus
- AdminSerializer
- InstituteConstraintTests
- create_admin
- control_panel/api/v1/serializers.py
- users/api/v1/views.py
- InstituteSocialLink
- ContactTests
- GalleryTests
- SocialLinkTests
- DynamicFieldsSerializer
- HasPlatformPermission
- ActiveAccountJWTAuthentication
- InstituteChildMixin
- training/api/v1/views.py
- PortalTrainingSerializer
- AdminReportInstitutesView
- institutes/api/v1/serializers.py
- NormalizedEmailSerializer
- AuthApiTests
- BreakdownTests
- BaseViewSet
- control_panel/api/v1/views.py
- OnBehalfTestCase
- CoverTests
- Dependency: Django 5.2.4
- Dependency: django-q2 1.8.0
- Dependency: django-redis 6.0.0
- Dependency: djangorestframework 3.16.0
- Dev extras: debug toolbar, django-extensions, ipdb, ipython, fabric3, pylint
- 4.3 Backend work not done
- InstituteCoverSerializer
- LocationApiTests
- registry.py
- helpers.py
- portal_summary
- InstituteDocumentSerializer
- day_bounds
- TrainingConstraintTests
- AdminInstituteListSerializer
- TrainingTests
- AdminCategoryViewSet
- delete_training
- EditInstituteTests
- change_status
- add_document
- Location
- update_admin
- StartDateRangeTests
- BucketTests
- review_document
- Notification
- PasswordChangeSerializer
- LocationModelTests
- StableOrderingFilter
- expire_trainings
- annotate_institute_public_categories
- TrainingReviewEventTests
- EnquiryListPeriodTests
- TrendTests
- AcceptInvitationSerializer
- PrivateStorage
- verify_otp
- SummaryTests
- institute_activity
- AdminTrainingFeaturedSerializer
- TrainingModule
- _trainings_count

## God Nodes (most connected - your core abstractions)
1. `Training` - 102 edges
2. `Institute` - 78 edges
3. `InstituteStatus` - 74 edges
4. `TrainingStatus` - 71 edges
5. `Enquiry` - 62 edges
6. `AdminInstitutesApiTests` - 52 edges
7. `RegistrationApiTests` - 49 edges
8. `Role` - 48 edges
9. `DynamicFieldsModelSerializer` - 41 edges
10. `BaseModel` - 39 edges

## Surprising Connections (you probably didn't know these)
- `Decision: PAN/VAT number unique, nine digits, contact telephone optional` --references--> `validate_pan_vat_number()`  [EXTRACTED]
  docs/System Design.md → apps/common/validators.py
- `2.2 Rules (`apps/enquiries/services.py`)` --references--> `submit_enquiry()`  [INFERRED]
  docs/enquiries-status.md → apps/enquiries/services.py
- `4.3 Backend work not done` --references--> `change_status()`  [INFERRED]
  docs/enquiries-status.md → apps/enquiries/services.py
- `2.1 Data (`apps/enquiries/models.py`)` --references--> `Enquiry`  [INFERRED]
  docs/enquiries-status.md → apps/enquiries/models.py
- `2.1 Data (`apps/enquiries/models.py`)` --references--> `EnquiryNote`  [INFERRED]
  docs/enquiries-status.md → apps/enquiries/models.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Enquiry milestone alerting: submit/convert services fire thresholds recorded once in the dedupe table** — docs_system_design_submit_enquiry, docs_system_design_change_status, docs_system_design_event_milestone, docs_system_design_notification_milestones, docs_system_design_notificationdedupe, docs_system_design_seats [EXTRACTED 1.00]
- **Notification dispatch pipeline: notify() looks up the registry, writes rows, queues email after commit** — docs_system_design_notify_service, docs_system_design_event_registry, docs_system_design_notification_model, docs_system_design_notificationdedupe, docs_system_design_notification_email_task, docs_system_design_savepoint_isolation [EXTRACTED 1.00]
- **Domain apps that call notify() and resolve their own recipients** — docs_system_design_users_app, docs_system_design_institutes_app, docs_system_design_training_app, docs_system_design_enquiries_app, docs_system_design_notify_service, docs_system_design_recipient_resolution [EXTRACTED 1.00]

## Communities (162 total, 70 thin omitted)

### Community 0 - ".create"
Cohesion: 0.05
Nodes (10): ActionQueryCountTests, AdminApiTests, CoverTests, LifecycleTests, PortalCreateTests, PortalEditTests, PortalPermissionTests, PortalTestCase (+2 more)

### Community 1 - "update_training"
Cohesion: 0.14
Nodes (13): replace_faqs(), _check_category(), _check_dates(), _check_sessions(), _check_venue(), _clean_shifts(), create_training(), duration_in_weeks() (+5 more)

### Community 2 - "training/models.py"
Cohesion: 0.19
Nodes (3): prefix_query(), TrainingLevel, TrainingShift

### Community 3 - ".beacon"
Cohesion: 0.08
Nodes (10): record_view(), AccessTests, BeaconTestCase, ClientAddressTests, CountingTests, NoIdentityTests, ThrottleTests, ValidationTests (+2 more)

### Community 4 - "institutes/api/v1/views.py"
Cohesion: 0.07
Nodes (17): CreateListDestroyViewSet, DestroyViewSet, GalleryReorderSerializer, InstituteProfileView, PortalContactView, PortalCoverView, PortalDocumentDownloadView, PortalDocumentViewSet (+9 more)

### Community 5 - "institutes/services.py"
Cohesion: 0.10
Nodes (22): InstituteGalleryImage, Meta, accept_invitation(), add_gallery_image(), annotate_profile_completion(), approve(), _at_least(), deactivate_location() (+14 more)

### Community 7 - "AdminTrainingSerializer"
Cohesion: 0.10
Nodes (10): admin_name(), AdminTrainingListSerializer, Meta, AdminTrainingSerializer, Meta, PortalTrainingListSerializer, Meta, TrainingContentFields (+2 more)

### Community 8 - "ActionAPIView"
Cohesion: 0.11
Nodes (7): IdentityScopedRateThrottle, ActionAPIView, RegisterSendOTPView, RegisterVerifyOTPView, SendOTPSerializer, SendOTPView, VerifyOTPView

### Community 9 - "InvitationTests"
Cohesion: 0.05
Nodes (5): InvitationTests, LocationTests, RegistrationOtpServiceTests, RemoveStaffTests, WorkflowTests

### Community 10 - "RegistrationApiTests"
Cohesion: 0.09
Nodes (3): SeatRaceTests, convert(), RegistrationApiTests

### Community 11 - "EditTests"
Cohesion: 0.06
Nodes (7): CreateTests, EditTests, ExpiryTests, ReviewTests, SubmitTests, TrainingTestCase, TransitionTableTests

### Community 13 - "viewsets.py"
Cohesion: 0.21
Nodes (16): CreateListRetrieveUpdateViewSet, CreateListUpdateDestroyViewSet, CreateListUpdateViewSet, CreateListViewSet, CreateRetrieveUpdateViewSet, CreateRetrieveViewSet, CreateUpdateViewSet, CreateViewSet (+8 more)

### Community 15 - "FilterTests"
Cohesion: 0.08
Nodes (9): DetailTests, FilterOptionTests, FilterTests, PublicTrainingTestCase, QueryCountTests, SearchTests, ShiftsAreShownTests, titles() (+1 more)

### Community 16 - "training app"
Cohesion: 0.09
Nodes (32): Category (two-level tree), common app (shared base classes and reference data), Core entities (section 3), expire_trainings daily job, Training.is_featured flag and set_featured, Institute model, Entity: InstituteCEO, Entity: InstituteContact (+24 more)

### Community 17 - "AdminReviewQueueTests"
Cohesion: 0.06
Nodes (4): AdminDashboardSummaryTests, AdminEnquiryTests, AdminReviewQueueTests, ControlPanelRoutesTests

### Community 18 - "PortalTrainingViewSet"
Cohesion: 0.21
Nodes (4): PortalTrainingViewSet, transition(), run(), with_content()

### Community 19 - "institutes app"
Cohesion: 0.09
Nodes (32): consume_otp(), admin/enquiries/ read-only monitor, Admin audience (Super Admin plus holders of matching manage_* permission, in-app only), Event admin.document_reuploaded, Event admin.institute_verification, Event admin.training_review, admin/institutes/{slug}/activity/ timeline, InstituteDocument (with rejection reason) (+24 more)

### Community 20 - "SubmitTests"
Cohesion: 0.09
Nodes (6): ChangeStatusTests, NoteTests, ServiceTestCase, submit(), SubmitTests, SummaryTests

### Community 21 - ".as_"
Cohesion: 0.11
Nodes (3): CEOTests, ProfileTests, SummaryTests

### Community 23 - "Institute"
Cohesion: 0.13
Nodes (15): AdminInstituteFilter, Meta, _document_items(), _institute_items(), pending_documents_count(), _reuploaded_documents(), review_queue(), _training_items() (+7 more)

### Community 24 - "Training"
Cohesion: 0.14
Nodes (11): _live_trainings_in_category(), DurationUnit, Training, Meta, _build_search_vector(), refresh_search_vector(), refresh_search_vectors(), refresh_category_trainings() (+3 more)

### Community 25 - "institutes/models.py"
Cohesion: 0.13
Nodes (13): _owner_prefetch(), DocumentStatus, InstituteType, InvitationStatus, MemberRole, InstituteContact, InstituteDocument, Meta (+5 more)

### Community 26 - "Enquiry"
Cohesion: 0.09
Nodes (23): NepalMobileField, EnquiryStatus, EnquiryType, PreferredTime, Enquiry, Meta, EnquiryNote, Meta (+15 more)

### Community 27 - "CappedLimitOffsetPaginationTests"
Cohesion: 0.17
Nodes (3): CappedLimitOffsetPagination, CappedLimitOffsetPaginationTests, limit_for()

### Community 28 - "SlugModel"
Cohesion: 0.20
Nodes (4): SlugModel, Meta, _slug_strip(), unique_slugify()

### Community 30 - "enquiries-status.md"
Cohesion: 0.11
Nodes (23): 1. In short, 3. Where the build differs from the prototype, 4.1 Before it works end to end, 4.2 Frontend changes against the prototype, 4.4 Risks and limits to know about, 4.5 Questions still open (numbers as in `docs/System Design.md`, section 8), 4. What needs changes, 5. How to check it (+15 more)

### Community 31 - "8. Open questions"
Cohesion: 0.10
Nodes (25): 4.5 Questions still open (1, 8, 14), Phase 2: Application (approve/reject/capacity) and learners, Availability: seats minus CONVERTED enquiries above zero, Categories: two-level tree with icon and hue, training uses a leaf, Auth: email + password, JWT RS256 via simplejwt, My enquiries: browser device token, last 90 days, 8. Open questions, Open question 1: enquiry retention (+17 more)

### Community 33 - "InstituteCategoriesTests"
Cohesion: 0.22
Nodes (4): entry(), InstituteCategoriesQueryTests, InstituteCategoriesTests, top_level()

### Community 34 - "control_panel/services.py"
Cohesion: 0.18
Nodes (19): add_gallery_image(), add_training(), delete_gallery_image(), _document_uploaded(), edit_training(), _log(), _profile_edited(), publish_training() (+11 more)

### Community 35 - "SubmitTests"
Cohesion: 0.07
Nodes (10): EnquiryCreateSerializer, Meta, VisitorEnquirySerializer, Meta, EnquiryCreateView, NoVisitorIdentityTests, PublicTestCase, SubmitTests (+2 more)

### Community 37 - "common/validators.py"
Cohesion: 0.11
Nodes (12): ValidatePanVatNumberTests, ValidatePhoneNumberTests, combine_date_parts(), get_today(), validate_coded_phone_number(), validate_dob(), validate_future_datetime(), validate_is_future_datetime() (+4 more)

### Community 39 - "notify() service (notification.services.notify)"
Cohesion: 0.14
Nodes (18): Claim: qcluster is not needed for enquiries, users.services.admins_with_permission, control_panel app (admin API under admin/), users.services.create_admin, Event admin.account_created (note to change initial password), notification app (apps/notification), Notification email task (django-q2, one per row), Notifications inbox API (notifications/) (+10 more)

### Community 40 - ".url"
Cohesion: 0.08
Nodes (6): AccessTests, DetailTests, ListTests, NoteTests, PortalTestCase, StatusChangeTests

### Community 43 - "training/api/v1/serializers.py"
Cohesion: 0.09
Nodes (16): LocationInputSerializer, FAQSerializer, Meta, FAQ, Meta, available_categories(), LearningOutcomeSerializer, Meta (+8 more)

### Community 44 - "CategoryConstraintTests"
Cohesion: 0.13
Nodes (3): CategoryConstraintTests, CategoryServiceTests, LoadCategoriesTests

### Community 46 - "settings/base.py"
Cohesion: 0.11
Nodes (3): Command, env_list(), load_jwt_key()

### Community 47 - "app_key/tests.py"
Cohesion: 0.05
Nodes (14): DistributedKeyAuthentication, DistributedAppKey, _cache_key(), forget_key(), is_valid_key(), parse_app_key(), forget_deleted_key(), AppKeyCorsTests (+6 more)

### Community 48 - "LoadLocationsTests"
Cohesion: 0.29
Nodes (3): level_counts(), load(), LoadLocationsTests

### Community 50 - "PortalTestCase"
Cohesion: 0.07
Nodes (8): AccessTests, IsolationTests, PeriodsTests, PortalTestCase, QueryCountTests, SummaryTests, TrainingTableTests, TrendTests

### Community 51 - "NotificationViewset"
Cohesion: 0.24
Nodes (4): NotificationViewset, mark_all_read(), mark_read(), unread_count()

### Community 53 - "enquiries/api/v1/views.py"
Cohesion: 0.08
Nodes (9): PortalEnquiryFilter, Meta, EnquiryNoteSerializer, Meta, PortalEnquiryListSerializer, Meta, PortalEnquirySerializer, Meta (+1 more)

### Community 54 - "DynamicFieldsModelSerializer"
Cohesion: 0.07
Nodes (15): LocationSerializer, Meta, DynamicFieldsModelSerializer, AdminInstituteEditSerializer, Meta, AdminInstituteSerializer, Meta, InstituteCEOSerializer (+7 more)

### Community 55 - "analytics/api/v1/views.py"
Cohesion: 0.13
Nodes (21): BreakdownQuerySerializer, BreakdownRowSerializer, BreakdownSerializer, PeriodOptionsSerializer, PeriodSerializer, PortalSummarySerializer, StatusShareSerializer, TrainingViewSerializer (+13 more)

### Community 56 - "AdminReportTestCase"
Cohesion: 0.17
Nodes (5): AccessTests, AdminReportTestCase, InstituteTableTests, PeriodsTests, QueryCountTests

### Community 59 - "PublicTrainingDetailSerializer"
Cohesion: 0.12
Nodes (6): duration_text(), format_class_days(), PublicTrainingDetailSerializer, Meta, PublicTrainingListSerializer, Meta

### Community 61 - "Notification event registry (registry.EVENTS)"
Cohesion: 0.23
Nodes (12): Update 2026-11-20: enquiry events now notify institute staff, Institute staff audience (owner and staff, in-app and email), Event document.rejected, Event enquiry.converted (other staff only), Event enquiry.new (plain enquiry or interest), Events institute.approved/.rejected/.info_requested/.suspended/.reinstated, Events milestone.enquiries/.interest/.converted, Notification event registry (registry.EVENTS) (+4 more)

### Community 63 - "notify"
Cohesion: 0.18
Nodes (3): Event, notify(), NotifyTests

### Community 65 - "Enquiry model (apps/enquiries)"
Cohesion: 0.24
Nodes (14): Changing the status rules (change_status), EnquiryNote, Seat check on submit does not lock the training, Enquiry statuses, types and preferred time, enquiries.services.change_status, enquiries app, Enquiry model (apps/enquiries), Enquiry statuses (seven, any to any) (+6 more)

### Community 66 - "InstituteProfileSerializer"
Cohesion: 0.25
Nodes (3): InstituteProfileSerializer, Meta, ResubmitView

### Community 67 - "OTPPurpose"
Cohesion: 0.23
Nodes (8): OTPPurpose, get_otp(), send_otp_email(), send_password_reset_otp(), send_registration_otp_email(), _deliver_otp(), send_otp_email_task(), send_registration_otp_email_task()

### Community 68 - "BaseModel"
Cohesion: 0.10
Nodes (12): BaseModel, Meta, Category, Meta, _check_parent(), create_category(), update_category(), AdminCategorySerializer (+4 more)

### Community 70 - "NotificationDedupe"
Cohesion: 0.20
Nodes (5): _fire_highest(), NotificationDedupe, Meta, claim(), mark_seen()

### Community 74 - "purge_old"
Cohesion: 0.18
Nodes (4): Command, purge_old(), purge_notifications(), PurgeTests

### Community 75 - "PublicTrainingViewSet"
Cohesion: 0.10
Nodes (8): duration_q(), TrainingFilter, Meta, as_options(), PublicTrainingViewSet, DurationBucket, StartBucket, start_date_range()

### Community 76 - "PortalTestCase"
Cohesion: 0.18
Nodes (4): EndToEndTests, PermissionMatrixTests, PortalTestCase, ResubmitTests

### Community 79 - "send_otp"
Cohesion: 0.22
Nodes (4): normalize_email(), _otp_keys(), send_otp(), send_registration_otp()

### Community 81 - "InstituteCEO"
Cohesion: 0.14
Nodes (13): _changed(), edit_institute(), _save_ceo(), _save_main_location(), PortalCEOView, InstituteCEO, InstituteLocation, Meta (+5 more)

### Community 83 - "enquiries/tests/test_services.py"
Cohesion: 0.11
Nodes (9): ReportPeriod, TrendInterval, TrainingViewDaily, Meta, _per_training(), training_table(), AdminEnquiryFilter, Meta (+1 more)

### Community 85 - "ReportSelectorTests"
Cohesion: 0.19
Nodes (5): admin_summary(), breakdown(), enquiry_trend(), noon(), ReportSelectorTests

### Community 86 - "Role"
Cohesion: 0.14
Nodes (4): Role, UserManager, User, Meta

### Community 87 - "training/services.py"
Cohesion: 0.13
Nodes (11): TrainingMode, TrainingLocation, admin_counts(), annotate_category_training_count(), annotate_institute_training_count(), institute_counts(), _notify_review_requested(), _ready_for_submission() (+3 more)

### Community 89 - "InstituteSummaryView"
Cohesion: 0.18
Nodes (4): InstituteActionRequiredSerializer, InstituteSummarySerializer, InstituteActionRequiredView, InstituteSummaryView

### Community 91 - "percent"
Cohesion: 0.17
Nodes (4): PortalTrainingRowSerializer, PortalTrainingsView, percent(), AdminInstituteConversionSerializer

### Community 92 - "TrainingStatus"
Cohesion: 0.22
Nodes (14): EventType, TrainingStatus, approve(), cancel(), _notify_outcome(), publish(), reject(), republish() (+6 more)

### Community 96 - "control_panel/api/v1/serializers.py"
Cohesion: 0.08
Nodes (18): AdminEnquiryListSerializer, Meta, AdminGalleryImageSerializer, AdminReportSummarySerializer, AdminReviewQueueSerializer, DashboardEnquiryCountsSerializer, DashboardInstituteCountsSerializer, DashboardTrainingCountsSerializer (+10 more)

### Community 97 - "users/api/v1/views.py"
Cohesion: 0.12
Nodes (7): LoginSerializer, LoginView, LogoutView, MeView, PasswordChangeView, RefreshView, UserStatusView

### Community 98 - "InstituteSocialLink"
Cohesion: 0.17
Nodes (11): AdminSocialLinkInputSerializer, _save_contact(), _save_social_links(), InstituteSocialLink, Meta, add_social_link(), _check_platform_free(), _set_website() (+3 more)

### Community 102 - "DynamicFieldsSerializer"
Cohesion: 0.14
Nodes (4): DynamicFieldsSerializer, AdminInstituteImagesSerializer, AdminTrainingCoverSerializer, CoverSerializer

### Community 103 - "HasPlatformPermission"
Cohesion: 0.15
Nodes (6): AdminDocumentDownloadView, AdminViewSet, HasAnyPlatformPermission, HasPlatformPermission, IsInstituteStaff, IsPlatformAdmin

### Community 105 - "InstituteChildMixin"
Cohesion: 0.18
Nodes (4): AdminDocumentCreateView, AdminDocumentReplaceView, AdminGalleryViewSet, InstituteChildMixin

### Community 106 - "training/api/v1/views.py"
Cohesion: 0.11
Nodes (7): build_category_tree(), build_tree(), CategoryTreeView, LocationTreeView, LocationViewSet, ReadOnlyViewSet, PublicInstituteViewSet

### Community 107 - "PortalTrainingSerializer"
Cohesion: 0.17
Nodes (4): AdminTrainingContentSerializer, Meta, PortalTrainingSerializer, Meta

### Community 109 - "institutes/api/v1/serializers.py"
Cohesion: 0.08
Nodes (13): validate_attachment(), EnquiryCountsSerializer, InstituteRegistrationSerializer, Meta, InvitationSerializer, Meta, StaffSerializer, Meta (+5 more)

### Community 110 - "NormalizedEmailSerializer"
Cohesion: 0.17
Nodes (4): NormalizedEmailSerializer, RegistrationOTPSerializer, RegistrationOTPVerifySerializer, VerifyOTPSerializer

### Community 114 - "control_panel/api/v1/views.py"
Cohesion: 0.10
Nodes (16): AdminCategoryFilter, Meta, AdminTrainingFilter, Meta, AdminDashboardSummarySerializer, DocumentReviewSerializer, AdminDashboardSummaryView, AdminEnquiryViewSet (+8 more)

### Community 123 - "4.3 Backend work not done"
Cohesion: 0.11
Nodes (14): 4.3 Backend work not done, Admin enquiries monitor listed as not built, Audit trail gap (change_status takes by, TODO(audit)), Dashboard analytics gap (needs analytics app and view counting), Seats left and availability filter gap, TrainingHub Backend System Design (DRAFT v0.6), admin/dashboard/summary/ endpoint, analytics app (planned) (+6 more)

### Community 124 - "InstituteCoverSerializer"
Cohesion: 0.33
Nodes (3): InstituteCoverSerializer, Meta, set_cover_img()

### Community 126 - "registry.py"
Cohesion: 0.29
Nodes (3): Channel, send(), send_notification_email()

### Community 127 - "helpers.py"
Cohesion: 0.08
Nodes (13): InstituteExperienceTests, _duration(), get_upload_path(), get_uuid_filename(), institute_experience(), membership_duration(), nested_getattr(), set_instance_fields() (+5 more)

### Community 129 - "InstituteDocumentSerializer"
Cohesion: 0.14
Nodes (6): AdminDocumentSerializer, Meta, AdminDocumentUploadSerializer, AdminDocumentView, InstituteDocumentSerializer, Meta

### Community 130 - "day_bounds"
Cohesion: 0.18
Nodes (4): change_percent(), day_bounds(), DayBoundsTests, PercentTests

### Community 135 - "delete_training"
Cohesion: 0.33
Nodes (4): DeleteTrainingTests, delete_training(), registration_open_q(), 2.4 Changes outside the new app

### Community 137 - "change_status"
Cohesion: 0.22
Nodes (6): change_status(), _notify_converted(), 2.2 Rules (`apps/enquiries/services.py`), 2.3 API (all under `/api/v1/`), 2.5 Tests (`apps/enquiries/tests/`), 2. What was built

### Community 139 - "Location"
Cohesion: 0.26
Nodes (7): LocationFilter, Meta, active_municipalities(), LocationLevel, MunicipalityType, Location, Meta

### Community 140 - "update_admin"
Cohesion: 0.31
Nodes (3): _set_permissions(), update_admin(), StatusApiTests

### Community 142 - "BucketTests"
Cohesion: 0.29
Nodes (3): buckets(), week_windows(), BucketTests

### Community 143 - "review_document"
Cohesion: 0.12
Nodes (6): _notify_status_change(), register(), reupload_document(), review_document(), DocumentEventTests, admins_with_permission()

### Community 144 - "Notification"
Cohesion: 0.23
Nodes (4): NotificationSerializer, Meta, Notification, Meta

### Community 145 - "PasswordChangeSerializer"
Cohesion: 0.15
Nodes (6): PasswordChangeSerializer, UpdateStatusSerializer, Meta, change_password(), _revoke_refresh_tokens(), set_status()

### Community 148 - "expire_trainings"
Cohesion: 0.20
Nodes (3): Command, expire_trainings(), expire_trainings()

### Community 149 - "annotate_institute_public_categories"
Cohesion: 0.25
Nodes (3): annotate_institute_public_categories(), annotate_institute_public_counts(), annotate_institute_public_training_modes()

### Community 153 - "AcceptInvitationSerializer"
Cohesion: 0.29
Nodes (3): AcceptInvitationSerializer, AcceptInvitationView, RegisterView

## Ambiguous Edges - Review These
- `Decision: hybrid mode dropped (2026-10-13)` → `PRD training modes: Physical, Online, Hybrid`  [AMBIGUOUS]
  docs/Training for Merojob (PRD).md · relation: conceptually_related_to
- `PRD institute locations (several, one main office)` → `Training venue: exactly one TrainingLocation, independent of institute offices`  [AMBIGUOUS]
  docs/Training for Merojob (PRD).md · relation: conceptually_related_to
- `Admin enquiries monitor listed as not built` → `admin/enquiries/ read-only monitor`  [AMBIGUOUS]
  docs/enquiries-status.md · relation: conceptually_related_to
- `Claim: qcluster is not needed for enquiries` → `Notification email task (django-q2, one per row)`  [AMBIGUOUS]
  docs/enquiries-status.md · relation: conceptually_related_to

## Knowledge Gaps
- **23 isolated node(s):** `Dependency: Django 5.2.4`, `Dependency: django-q2 1.8.0`, `Dependency: django-redis 6.0.0`, `Dependency: djangorestframework 3.16.0`, `Dev extras: debug toolbar, django-extensions, ipdb, ipython, fabric3, pylint` (+18 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 939 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **70 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Training` connect `Training` to `.create`, `update_training`, `training/models.py`, `TrainingConstraintTests`, `institutes/api/v1/views.py`, `TrainingTests`, `AdminTrainingSerializer`, `delete_training`, `change_status`, `EditTests`, `AdminTrainingViewSet`, `AdminInstitutesApiTests`, `FilterTests`, `AdminReviewQueueTests`, `PortalTrainingViewSet`, `SubmitTests`, `annotate_institute_public_categories`, `expire_trainings`, `Institute`, `institutes/models.py`, `Enquiry`, `SlugModel`, `institute_activity`, `_trainings_count`, `SubmitTests`, `training/api/v1/serializers.py`, `analytics/api/v1/views.py`, `PublicTrainingDetailSerializer`, `AdminTrainingsFeaturedAndReviewApiTests`, `EnquiryEventTests`, `BaseModel`, `PublicTrainingViewSet`, `enquiries/tests/test_services.py`, `training/services.py`, `InstituteSummaryView`, `TrainingStatus`, `control_panel/api/v1/serializers.py`, `training/api/v1/views.py`, `PortalTrainingSerializer`, `control_panel/api/v1/views.py`?**
  _High betweenness centrality (0.117) - this node is a cross-community bridge._
- **Are the 68 inferred relationships involving `Training` (e.g. with `TrainingViewSerializer` and `TrainingViewDaily`) actually correct?**
  _`Training` has 68 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Dependency: Django 5.2.4`, `Dependency: django-q2 1.8.0`, `Dependency: django-redis 6.0.0` to the rest of the system?**
  _23 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `.create` be split into smaller, more focused modules?**
  _Cohesion score 0.0504828797190518 - nodes in this community are weakly interconnected._
- **Why does `Enquiry` connect `Enquiry` to `institutes/api/v1/views.py`, `change_status`, `RegistrationApiTests`, `AdminReviewQueueTests`, `SubmitTests`, `Institute`, `Training`, `institutes/models.py`, `PortalEnquiryNoteView`, `SubmitTests`, `.url`, `enquiries/api/v1/views.py`, `analytics/api/v1/views.py`, `EnquiryConstraintTests`, `EnquiryEventTests`, `BaseModel`, `enquiries/tests/test_services.py`, `ReportSelectorTests`, `InstituteSummaryView`, `control_panel/api/v1/serializers.py`, `control_panel/api/v1/views.py`?**
  _High betweenness centrality (0.081) - this node is a cross-community bridge._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Decision: hybrid mode dropped (2026-10-13)` and `PRD training modes: Physical, Online, Hybrid`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `PRD institute locations (several, one main office)` and `Training venue: exactly one TrainingLocation, independent of institute offices`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
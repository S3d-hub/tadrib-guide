{
    'name': 'Tadrib University Guide',
    'version': '1.0',
    'summary': 'دليل التدريب التعاوني للجامعات والطلاب والشركات',
    'category': 'Education',
    'author': 'Your Name',
    'depends': ['base'],
    'data': [
        # 1. نثبت الشاشات المستقلة أولاً
        'views/tadrib_student_views.xml',
        'views/tadrib_company_views.xml',
        'views/tadrib_company_requirement_views.xml',
        'views/tadrib_company_benefit_views.xml',
        'views/tadrib_company_review_views.xml',
        'views/tadrib_training_application_views.xml',
        'views/tadrib_weekly_report_views.xml',
                'views/tadrib_training_period_views.xml',
        'views/tadrib_alternative_company_views.xml',
        
        # 2. نثبت ملف الجامعة الآن بعد ما قرأ أودو ملف الطلاب
        'views/tadrib_university_views.xml',
        
        # 3. ملف المنيو في الأخير دائماً
        'views/tadrib_menus.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
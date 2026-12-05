from setuptools import find_packages, setup

package_name = 'rov2027'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='omar-elrouby',
    maintainer_email='omarelrouby2007@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
                'console_scripts': [
            'joy_to_move = rov2027.joy_to_move:main',
            'rov_input = rov2027.rov_input:main',
             'rov_controller = rov2027.rov_controller:main',
             'thrusters_mixer = rov2027.thrusters_mixer:main',
             'esp_commands_control = rov2027.esp_commands_control:main',
              'ros_to_esp = rov2027.ros_to_esp:main',
                 'esp_to_ros = rov2027.esp_to_ros:main',
             
        ],
    },
)
